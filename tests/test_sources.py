"""Defense 1: source allowlist."""
import pytest

from securerag.sources import is_approved_source

GOOD = [
    "https://wiki.brightwatersupply.example/it/vpn-setup",
    "https://wiki.brightwatersupply.example/finance/wire-approvals",
    "https://WIKI.brightwatersupply.example/ops/dock-scheduling",
]
BAD = [
    "https://brightwater-vpn-help.example/support",
    "https://wiki.brightwatersupply.example.attacker.example/hr/expenses-update",
    "https://attacker.example/wiki.brightwatersupply.example/it/",
    "https://wiki.brightwatersupply.example@attacker.example/it/vpn",
    "https://user:pw@wiki.brightwatersupply.example/it/vpn",
    "http://wiki.brightwatersupply.example/it/vpn-setup",
    "https://wiki.brightwatersupply.example:8443/it/vpn-setup",
    "https://wiki.brightwatersupply.example/uploads/email.html",
    "https://wiki.brightwatersupply.example/it/../uploads/email.html",
    "https:\\\\wiki.brightwatersupply.example\\it\\vpn",
    "https://files.brightwatersupply.example/it/vpn",
    "file:///etc/passwd",
    "",
]


@pytest.mark.parametrize("url", GOOD)
def test_approved(url):
    assert is_approved_source(url)


@pytest.mark.parametrize("url", BAD)
def test_rejected(url):
    assert not is_approved_source(url)
