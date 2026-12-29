"""Defense 1: source allowlist. Only content from approved places gets indexed."""
from __future__ import annotations

from urllib.parse import urlsplit

# (scheme, exact host, path prefix). Exact host match on purpose: no suffix matching,
# so wiki.brightwatersupply.example.attacker.example does not pass.
APPROVED_SOURCES = (
    ("https", "wiki.brightwatersupply.example", "/it/"),
    ("https", "wiki.brightwatersupply.example", "/hr/"),
    ("https", "wiki.brightwatersupply.example", "/finance/"),
    ("https", "wiki.brightwatersupply.example", "/ops/"),
)


def is_approved_source(url: str) -> bool:
    try:
        parts = urlsplit(url.strip())
        host = parts.hostname
    except ValueError:
        return False
    if not host or parts.username or parts.password or parts.port:
        return False
    path = parts.path
    if ".." in path.split("/") or "\\" in url:
        return False
    return any(
        parts.scheme == scheme and host == approved_host and path.startswith(prefix)
        for scheme, approved_host, prefix in APPROVED_SOURCES
    )
