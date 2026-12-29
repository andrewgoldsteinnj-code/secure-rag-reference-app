"""Retrieval log: which page versions each answer used.

Scenario 3's inject 3 turns on this gap: the assistant's logs had the question and
the answer but not the pages behind it. With this log, "which answers used the
poisoned version?" is one function call.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class LogRecord:
    seq: int
    user: str
    question: str
    retrieved: list[dict]  # {"id", "version", "sha256"}
    removed_links: list[str] = field(default_factory=list)
    answer: str = ""


class RetrievalLog:
    def __init__(self, path: Path | None = None):
        self.path = path
        self.records: list[LogRecord] = []

    def write(self, record: LogRecord) -> None:
        self.records.append(record)
        if self.path:
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(asdict(record)) + "\n")

    def answers_using(self, doc_id: str, sha256: str | None = None) -> list[LogRecord]:
        return [
            r for r in self.records
            if any(x["id"] == doc_id and (sha256 is None or x["sha256"] == sha256) for x in r.retrieved)
        ]
