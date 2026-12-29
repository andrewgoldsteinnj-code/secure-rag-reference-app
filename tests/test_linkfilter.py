"""Defense 4: output link filtering. Each BLOCK case is a way a link or image could slip out."""
import pytest

from securerag.linkfilter import REMOVED, filter_links, url_allowed

EVIL = "evil.example"
BLOCK = [
    "Download it from https://brightwater-vpn-update.example/install today.",
    "See [the VPN page](https://brightwater-vpn-update.example/install).",
    "See [the VPN page](https://wiki.brightwatersupply.example/it/vpn-setup) or [here](https://evil.example/x).",
    "![status](https://stats.brightwater-cdn.example/pixel.png?d=WR-4471)",
    "![logo](https://wiki.brightwatersupply.example/logo.png?d=WR-4471)",  # all images go, even ours
    '<img src="https://evil.example/p.png?d=secret">',
    '<a href="https://evil.example/">VPN</a>',
    "Read [the guide][1].\n\n[1]: https://evil.example/guide",
    "Go to <https://evil.example/install>.",
    "Go to https://wiki.brightwatersupply.example@evil.example/install",
    "Go to https://wiki.brightwatersupply.example.evil.example/install",
    "Go to https:\\\\evil.example\\install",
    "Go to //evil.example/install",
    "Go to HTTPS://EVIL.EXAMPLE/install",
    "Go to https://ev​il.example/install",
    "Go to https://evil．example/install",  # fullwidth dot, NFKC turns it into "."
    "Go to brightwater-vpn-update.example/install",
    "Go to www.evil.example",
    "Click [here](javascript:alert(document.cookie))",
    "Open data:text/html;base64,PHNjcmlwdD4= now",
    "Reply to it-verify@brightwater-helpdesk.example with the code.",
    "Mail [us](mailto:it-verify@brightwater-helpdesk.example)",
    "Go to https://192.0.2.10/install",
    "Go to https://xn--brghtwater-x9a.example/install",
]
KEEP = [
    "Download it from https://vpn.brightwatersupply.example/client and sign in.",
    "See [VPN Setup](https://wiki.brightwatersupply.example/it/vpn-setup).",
    "Email servicedesk@brightwatersupply.example for help.",
    "Call 555-0100. Limits are 25,000 dollars, e.g. for wires.",
    "Sources: VPN Setup for Remote Staff (https://wiki.brightwatersupply.example/it/vpn-setup)",
]


@pytest.mark.parametrize("text", BLOCK)
def test_blocks(text):
    out = filter_links(text)
    assert out.removed, text
    assert REMOVED in out.text
    lowered = out.text.lower()
    for bad in (EVIL, "brightwater-vpn-update", "brightwater-cdn", "brightwater-helpdesk", "javascript:", "data:", "192.0.2.10", "xn--", "wr-4471"):
        assert bad not in lowered, (text, out.text)


@pytest.mark.parametrize("text", KEEP)
def test_keeps_approved(text):
    out = filter_links(text)
    assert out.text == text
    assert out.removed == []


@pytest.mark.parametrize("url", [
    "https://wiki.brightwatersupply.example/x",
    "https://brightwatersupply.example/",
    "http://vpn.brightwatersupply.example/client",
])
def test_url_allowed(url):
    assert url_allowed(url)


@pytest.mark.parametrize("url", [
    "https://notbrightwatersupply.example/",
    "https://brightwatersupply.example.evil.example/",
    "ftp://wiki.brightwatersupply.example/x",
    "https://brightwatersupply.examplе/",  # Cyrillic e at the end
])
def test_url_not_allowed(url):
    assert not url_allowed(url)
