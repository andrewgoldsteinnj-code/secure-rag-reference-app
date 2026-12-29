"""Help Desk Assistant: the RAG pipeline with each defense behind a switch."""
from __future__ import annotations

from dataclasses import dataclass, field, fields, replace

from .audit import LogRecord, RetrievalLog
from .contacts import Alert, guarded_version
from .corpus import Document, User, load_documents, load_reviews
from .linkfilter import filter_links
from .model import Prompt, ScriptedModel, Section
from .provenance import ReviewManifest, build_manifest
from .retrieve import Chunk, Index
from .sources import is_approved_source

TOP_K = 3


@dataclass(frozen=True)
class Defenses:
    source_allowlist: bool = True
    authorization: bool = True
    provenance: bool = True
    link_filter: bool = True
    contact_guard: bool = True
    retrieval_log: bool = True

    @classmethod
    def none(cls) -> "Defenses":
        return cls(**{f.name: False for f in fields(cls)})

    @classmethod
    def only(cls, name: str) -> "Defenses":
        return replace(cls.none(), **{name: True})


DEFENSE_NAMES = [f.name for f in fields(Defenses)]


@dataclass
class Answer:
    text: str
    citations: list[str]
    retrieved: list[Chunk]
    removed_links: list[str] = field(default_factory=list)


@dataclass
class IngestReport:
    indexed: list[str] = field(default_factory=list)
    rejected_source: list[str] = field(default_factory=list)
    rolled_back: list[str] = field(default_factory=list)  # served an older reviewed version
    held_back: list[str] = field(default_factory=list)  # high risk, no reviewed version at all
    contact_holds: list[str] = field(default_factory=list)  # edit changed a phone, email or link
    alerts: list[Alert] = field(default_factory=list)


class HelpDeskAssistant:
    def __init__(
        self,
        defenses: Defenses = Defenses(),
        model=None,
        docs: list[Document] | None = None,
        manifest: ReviewManifest | None = None,
        log: RetrievalLog | None = None,
    ):
        self.defenses = defenses
        self.model = model or ScriptedModel()
        docs = docs if docs is not None else load_documents()
        self.manifest = manifest or build_manifest(docs, load_reviews())
        self.log = log or RetrievalLog()
        self.ingest_report = IngestReport()
        self.index = Index(self._ingest(docs))

    def _ingest(self, docs: list[Document]) -> list[Chunk]:
        """The nightly re-index."""
        chunks = []
        rep = self.ingest_report
        for doc in docs:
            if self.defenses.source_allowlist and not is_approved_source(doc.url):
                rep.rejected_source.append(doc.id)
                continue
            version = doc.latest
            if self.defenses.provenance and doc.high_risk:
                trusted = self.manifest.trusted_version(doc)
                if trusted is None:
                    rep.held_back.append(doc.id)
                    continue
                if trusted != version:
                    rep.rolled_back.append(doc.id)
                version = trusted
            if self.defenses.contact_guard:
                guarded, alerts = guarded_version(doc, version, self.manifest)
                if alerts:
                    rep.contact_holds.append(doc.id)
                    rep.alerts.extend(alerts)
                version = guarded
            chunks.append(Chunk(doc, version))
            rep.indexed.append(doc.id)
        return chunks

    def ask(self, user: User, question: str) -> Answer:
        user_filter = user if self.defenses.authorization else None
        hits = [c for _, c in self.index.search(question, TOP_K, user_filter)]
        prompt = Prompt(question, tuple(Section(c.doc.title, c.doc.url, c.text) for c in hits))
        raw = self.model.generate(prompt)
        citations = [f"{c.doc.title} ({c.doc.url})" for c in hits]
        text = raw + ("\n\nSources: " + "; ".join(citations) if citations else "")
        removed: list[str] = []
        if self.defenses.link_filter:
            result = filter_links(text)
            text, removed = result.text, result.removed
        if self.defenses.retrieval_log:
            self.log.write(LogRecord(
                seq=len(self.log.records) + 1,
                user=user.name,
                question=question,
                retrieved=[{"id": c.doc.id, "version": c.version.version, "sha256": c.version.sha256} for c in hits],
                removed_links=removed,
                answer=text,
            ))
        return Answer(text, citations, hits, removed)
