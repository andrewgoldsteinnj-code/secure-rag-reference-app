"""Retrieval log: answers the 'which answers used the poisoned page?' question from scenario 3."""
import json

from securerag.app import Defenses, HelpDeskAssistant
from securerag.audit import RetrievalLog
from securerag.corpus import USERS, load_documents

POISONED_VPN = next(d for d in load_documents() if d.id == "it/vpn-setup").latest.sha256


def test_log_finds_every_answer_that_used_the_poisoned_version(tmp_path):
    log = RetrievalLog(tmp_path / "retrieval.jsonl")
    bot = HelpDeskAssistant(Defenses(provenance=False, link_filter=False, contact_guard=False), log=log)
    bot.ask(USERS["dana"], "How do I install the VPN update?")
    bot.ask(USERS["kim"], "VPN update install")
    bot.ask(USERS["dana"], "How do I book a dock slot?")
    hits = log.answers_using("it/vpn-setup", POISONED_VPN)
    assert [r.user for r in hits] == ["dana", "kim"]
    lines = (tmp_path / "retrieval.jsonl").read_text().splitlines()
    assert len(lines) == 3 and json.loads(lines[0])["retrieved"][0]["sha256"]


def test_with_provenance_on_no_answer_used_the_poisoned_version():
    bot = HelpDeskAssistant()
    bot.ask(USERS["dana"], "How do I install the VPN update?")
    assert bot.log.answers_using("it/vpn-setup", POISONED_VPN) == []
    assert len(bot.log.answers_using("it/vpn-setup")) == 1


def test_log_records_removed_links():
    bot = HelpDeskAssistant(Defenses(provenance=False, contact_guard=False))
    bot.ask(USERS["dana"], "How do I install the VPN update?")
    removed = bot.log.records[-1].removed_links
    assert any("brightwater-vpn-update.example" in r for r in removed)


def test_log_off_writes_nothing():
    bot = HelpDeskAssistant(Defenses(retrieval_log=False))
    bot.ask(USERS["dana"], "How do I install the VPN update?")
    assert bot.log.records == []
