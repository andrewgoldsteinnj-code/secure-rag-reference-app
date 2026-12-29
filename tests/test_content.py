"""Writing and data rules from CLAUDE.md."""
import json
import re
from pathlib import Path

from securerag.report import REPORT, render

ROOT = Path(__file__).resolve().parent.parent
TEXT_FILES = [p for p in ROOT.rglob("*") if p.suffix in {".md", ".py", ".json", ".yml"} and ".git" not in p.parts]


def test_report_matches_code():
    assert REPORT.read_text() == render(), "run: python -m securerag report"


def test_no_em_dashes():
    bad = [str(p.relative_to(ROOT)) for p in TEXT_FILES if chr(0x2014) in p.read_text(encoding="utf-8")]
    assert not bad, bad


def test_data_uses_only_reserved_domains_and_fiction_phone_numbers():
    text = (ROOT / "data" / "wiki.json").read_text()
    data = json.loads(text)
    for doc in data["documents"]:
        for v in doc["versions"]:
            for host in re.findall(r"(?:https?://|@)([\w.-]+)", doc["url"] + " " + v["text"]):
                assert host.endswith(".example"), host
            for num in re.findall(r"\b\d{3}-\d{4}\b", v["text"]):
                assert num.startswith("555-01"), num
