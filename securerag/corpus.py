"""Load the fictional wiki and the review records."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@dataclass(frozen=True)
class Version:
    version: int
    text: str
    edited_by: str
    # Typed into the page by whoever edited it. Never trusted (DECISIONS D5).
    claimed_reviewer: str | None = None

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Document:
    id: str
    url: str
    title: str
    groups: frozenset[str]
    high_risk: bool
    versions: tuple[Version, ...] = field(default=())

    @property
    def latest(self) -> Version:
        return self.versions[-1]

    def version(self, number: int) -> Version | None:
        return next((v for v in self.versions if v.version == number), None)


@dataclass(frozen=True)
class User:
    name: str
    groups: frozenset[str]


# Fictional staff used by the demo and the tests.
USERS = {
    "dana": User("dana", frozenset({"employees"})),
    "kim": User("kim", frozenset({"contractors"})),
    "sam": User("sam", frozenset({"employees", "finance"})),
}


def load_documents(path: Path | None = None) -> list[Document]:
    raw = json.loads((path or DATA_DIR / "wiki.json").read_text())
    docs = []
    for d in raw["documents"]:
        versions = tuple(
            Version(v["version"], v["text"], v["edited_by"], v.get("reviewed_by")) for v in d["versions"]
        )
        docs.append(Document(d["id"], d["url"], d["title"], frozenset(d["groups"]), d["high_risk"], versions))
    return docs


def load_reviews(path: Path | None = None) -> list[dict]:
    return json.loads((path or DATA_DIR / "reviews.json").read_text())["reviews"]
