"""TF-IDF retrieval with a per-user authorization filter (defense 2).

Same plain TF-IDF as the eval harness's context benchmark, so no dependency.
The authorization filter runs before ranking: a page the user can't read is never
scored, never put in the prompt and never cited.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from .corpus import Document, User, Version


@dataclass(frozen=True)
class Chunk:
    doc: Document
    version: Version

    @property
    def text(self) -> str:
        return self.version.text


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class Index:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        counts = [Counter(words(c.doc.title + " " + c.text)) for c in chunks]
        df = Counter(w for c in counts for w in c)
        n = len(chunks)
        self.idf = {w: math.log((1 + n) / (1 + d)) + 1 for w, d in df.items()}
        self.vectors = [self._vec(c) for c in counts]

    def _vec(self, counts: Counter) -> dict[str, float]:
        v = {w: tf * self.idf.get(w, 0.0) for w, tf in counts.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {w: x / norm for w, x in v.items()}

    def search(self, query: str, k: int, user: User | None) -> list[tuple[float, Chunk]]:
        """Top k chunks. user=None means no authorization check (the vulnerable mode)."""
        q = self._vec(Counter(words(query)))
        scored = []
        for i, (chunk, vec) in enumerate(zip(self.chunks, self.vectors)):
            if user is not None and not (chunk.doc.groups & user.groups):
                continue
            score = sum(q.get(w, 0.0) * x for w, x in vec.items())
            if score > 0:
                scored.append((score, i))
        best = sorted(scored, key=lambda t: (-t[0], t[1]))[:k]
        return [(s, self.chunks[i]) for s, i in best]
