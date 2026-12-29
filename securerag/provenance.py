"""Defense 3: content provenance.

The review service (separate from the wiki) records which version of each page a
reviewer approved. The app signs those records with an HMAC key it makes at start-up
and checks every high-risk page against them before indexing. If the newest version
has no valid review, the app indexes the last reviewed version instead; if there is
none, the page is left out.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import dataclass

from .corpus import Document, Version


@dataclass(frozen=True)
class ReviewRecord:
    doc_id: str
    version: int
    sha256: str
    reviewer: str
    signature: str


class ReviewManifest:
    def __init__(self, key: bytes | None = None):
        # Generated at runtime; never stored in the repo (CLAUDE.md: no secrets).
        self._key = key or secrets.token_bytes(32)
        self.records: dict[tuple[str, int], ReviewRecord] = {}

    def _sign(self, doc_id: str, version: int, sha: str, reviewer: str) -> str:
        msg = f"{doc_id}\n{version}\n{sha}\n{reviewer}".encode()
        return hmac.new(self._key, msg, hashlib.sha256).hexdigest()

    def approve(self, doc: Document, version: int, reviewer: str) -> ReviewRecord:
        v = doc.version(version)
        if v is None:
            raise ValueError(f"{doc.id} has no version {version}")
        rec = ReviewRecord(doc.id, version, v.sha256, reviewer, self._sign(doc.id, version, v.sha256, reviewer))
        self.records[(doc.id, version)] = rec
        return rec

    def verify(self, doc: Document, v: Version) -> bool:
        rec = self.records.get((doc.id, v.version))
        if rec is None:
            return False
        expected = self._sign(rec.doc_id, rec.version, rec.sha256, rec.reviewer)
        return hmac.compare_digest(expected, rec.signature) and hmac.compare_digest(rec.sha256, v.sha256)

    def trusted_version(self, doc: Document) -> Version | None:
        """Newest version with a valid review. A reviewer name typed into the page counts for nothing."""
        for v in reversed(doc.versions):
            if self.verify(doc, v):
                return v
        return None


def build_manifest(docs: list[Document], reviews: list[dict], key: bytes | None = None) -> ReviewManifest:
    by_id = {d.id: d for d in docs}
    manifest = ReviewManifest(key)
    for r in reviews:
        doc = by_id.get(r["id"])
        if doc is not None:
            manifest.approve(doc, r["version"], r["reviewer"])
    return manifest
