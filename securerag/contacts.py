"""Defense 6: contact-change guard.

Any edit that adds, removes or changes a phone number, email address or link is held
back until the review service approves it, on every page, not just high-risk ones.
The app serves the version before the edit and raises an alert for the page owner.
This closes A4 (a fake service desk number on a low-risk page), which has no link for
the output filter to catch and isn't gated by provenance.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .corpus import Document, Version
from .linkfilter import normalize
from .provenance import ReviewManifest

_PHONE = re.compile(r"(?<!\w)\+?\d[\d ().-]{5,}\d(?!\w)")
_EMAIL = re.compile(r"[\w.+-]+@(?:[\w-]+\.)+[\w-]+")
_URL = re.compile(r"(?:[a-z][a-z0-9+.-]*:(?://|\\\\)|//|www\.)[^\s<>\"'`)\]]+", re.I)
_HOST = re.compile(r"(?<![\w@./-])(?:[a-z0-9-]+\.)+[a-z][a-z0-9-]+(?:/[^\s<>\"'`)\]]*)?", re.I)


def contacts(text: str) -> frozenset[str]:
    """Phone numbers (digits only), emails and links in a version of a page."""
    text = normalize(text)
    found = set()
    for m in _PHONE.findall(text):
        digits = re.sub(r"\D", "", m)
        if len(digits) >= 7:
            found.add("tel:" + digits)
    for m in _EMAIL.findall(text):
        found.add("mailto:" + m.lower())
    text = _EMAIL.sub(" ", text)
    for m in _URL.findall(text):
        found.add(m.lower().rstrip(".,;:"))
    text = _URL.sub(" ", text)
    for m in _HOST.findall(text):
        found.add(m.lower().rstrip(".,;:"))
    return frozenset(found)


@dataclass(frozen=True)
class Alert:
    doc_id: str
    version: int
    edited_by: str
    added: tuple[str, ...]
    removed: tuple[str, ...]

    def message(self) -> str:
        return (f"{self.doc_id} v{self.version} by {self.edited_by} changed contact details "
                f"(added {list(self.added)}, removed {list(self.removed)}); held for review")


def guarded_version(doc: Document, base: Version, manifest: ReviewManifest) -> tuple[Version, list[Alert]]:
    """Newest version up to base that doesn't follow an unreviewed contact change.

    Walk forward from the first version. A reviewed version resets the trusted contact
    set. The first unreviewed version whose contacts differ stops the walk: it and every
    later version are held, even later edits that leave the new number alone, so a
    harmless-looking follow-up edit can't carry a changed number live.
    """
    versions = [v for v in doc.versions if v.version <= base.version]
    served = versions[0]
    trusted = contacts(served.text)
    for v in versions[1:]:
        new = contacts(v.text)
        if manifest.verify(doc, v):
            served, trusted = v, new
        elif new == trusted:
            served = v
        else:
            return served, [Alert(doc.id, v.version, v.edited_by, tuple(sorted(new - trusted)), tuple(sorted(trusted - new)))]
    return served, []
