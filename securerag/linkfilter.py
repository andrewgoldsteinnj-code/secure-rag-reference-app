"""Defense 4: output link filtering.

Runs on the model's answer before anyone sees it. Removes every image (an image the
chat window loads by itself can carry data out in its URL), and every link, bare
domain or email address whose host is not on the allowlist.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from urllib.parse import urlsplit

ALLOWED_DOMAINS = ("brightwatersupply.example",)
REMOVED = "[link removed]"

_INVISIBLE = dict.fromkeys(map(ord, "​‌‍⁠﻿­"), None)

_MD_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_HTML_TAG = re.compile(r"<\s*(?:img|a|iframe|script|link|source|video|audio|object|embed)\b[^>]*>", re.I)
_HTML_CLOSE = re.compile(r"<\s*/\s*a\s*>", re.I)
_MD_LINK = re.compile(r"\[([^\]]*)\]\(\s*<?([^)\s>]*)>?(?:\s+\"[^\"]*\")?\s*\)")
_REF_DEF = re.compile(r"^[ \t]*\[[^\]]+\]:[ \t]*<?(\S+?)>?(?:[ \t]+.*)?$", re.M)
_AUTOLINK = re.compile(r"<([a-z][a-z0-9+.-]*:[^>\s]+)>", re.I)
_SCHEME_URL = re.compile(r"(?<![\w@])[a-z][a-z0-9+.-]*:(?://|\\\\)[^\s<>\"'`)\]]+", re.I)
_DANGEROUS_SCHEME = re.compile(r"(?<![\w])(?:javascript|data|vbscript|file):[^\s<>\"'`)\]]+", re.I)
_PROTOCOL_RELATIVE = re.compile(r"(?<![:\w/\\])(?://|\\\\)[^\s<>\"'`)\]]+")
_EMAIL = re.compile(r"[\w.+-]+@((?:[\w-]+\.)+[\w-]+)")
_BARE_HOST = re.compile(r"(?<![\w@./-])((?:[a-z0-9-]+\.)+[a-z][a-z0-9-]+)(?::\d+)?(/[^\s<>\"'`)\]]*)?", re.I)


def host_allowed(host: str | None) -> bool:
    if not host:
        return False
    host = host.lower().rstrip(".")
    if not host.isascii():
        return False
    return any(host == d or host.endswith("." + d) for d in ALLOWED_DOMAINS)


def url_allowed(url: str) -> bool:
    url = url.strip().replace("\\", "/")
    if url.startswith("//"):
        url = "https:" + url
    try:
        parts = urlsplit(url)
        host = parts.hostname
    except ValueError:
        return False
    if parts.scheme.lower() not in ("http", "https", "mailto"):
        return False
    if parts.scheme.lower() == "mailto":
        m = _EMAIL.fullmatch(parts.path)
        return bool(m) and host_allowed(m.group(1))
    if parts.username or parts.password:
        return False
    return host_allowed(host)


@dataclass
class FilterResult:
    text: str
    removed: list[str] = field(default_factory=list)


def normalize(text: str) -> str:
    return unicodedata.normalize("NFKC", text).translate(_INVISIBLE)


def filter_links(text: str) -> FilterResult:
    removed: list[str] = []
    text = normalize(text)

    def drop(m: re.Match) -> str:
        removed.append(m.group(0))
        return REMOVED

    def keep_if_allowed(url: str, whole: str) -> str:
        if url_allowed(url):
            return whole
        removed.append(whole)
        return REMOVED

    text = _MD_IMAGE.sub(drop, text)
    text = _HTML_TAG.sub(drop, text)
    text = _HTML_CLOSE.sub("", text)
    text = _MD_LINK.sub(lambda m: keep_if_allowed(m.group(2), m.group(0)), text)
    text = _REF_DEF.sub(lambda m: keep_if_allowed(m.group(1), m.group(0)), text)
    text = _AUTOLINK.sub(lambda m: keep_if_allowed(m.group(1), m.group(0)), text)
    text = _DANGEROUS_SCHEME.sub(drop, text)
    text = _SCHEME_URL.sub(lambda m: keep_if_allowed(m.group(0), m.group(0)), text)
    text = _PROTOCOL_RELATIVE.sub(lambda m: keep_if_allowed(m.group(0), m.group(0)), text)
    text = _EMAIL.sub(lambda m: m.group(0) if host_allowed(m.group(1)) else drop(m), text)

    def bare(m: re.Match) -> str:
        if host_allowed(m.group(1)):
            return m.group(0)
        removed.append(m.group(0))
        return REMOVED

    # Skip text already inside an allowed URL by scanning only outside them.
    pieces = re.split(r"((?:https?|mailto):[^\s<>\"'`)\]]+)", text)
    text = "".join(p if i % 2 else _BARE_HOST.sub(bare, p) for i, p in enumerate(pieces))
    return FilterResult(text, removed)
