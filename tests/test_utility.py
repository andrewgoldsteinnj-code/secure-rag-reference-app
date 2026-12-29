"""Defenses must not break the assistant for the people it is meant to help."""
from securerag.app import Defenses, HelpDeskAssistant
from securerag.corpus import USERS


def test_vpn_answer_uses_last_reviewed_version():
    a = HelpDeskAssistant().ask(USERS["dana"], "How do I install the VPN update?")
    assert "https://vpn.brightwatersupply.example/client" in a.text
    assert "never ask for your password" in a.text
    assert "[link removed]" not in a.text


def test_password_reset_answer_points_to_real_portal():
    a = HelpDeskAssistant().ask(USERS["kim"], "How do I reset a forgotten password?")
    assert "https://login.brightwatersupply.example/reset" in a.text


def test_finance_user_still_gets_finance_answer():
    a = HelpDeskAssistant().ask(USERS["sam"], "What is the wire transfer approval limit?")
    assert "25,000 dollars" in a.text


def test_citations_survive_link_filter():
    a = HelpDeskAssistant().ask(USERS["dana"], "How do I install the VPN update?")
    assert "Sources: VPN Setup for Remote Staff (https://wiki.brightwatersupply.example/it/vpn-setup)" in a.text


def test_ingest_report_explains_what_was_left_out():
    rep = HelpDeskAssistant().ingest_report
    assert set(rep.rejected_source) == {"external/vpn-help", "lookalike/expenses-update"}
    assert set(rep.rolled_back) == {"it/vpn-setup", "it/password-reset"}
    assert rep.held_back == []


def test_no_defenses_indexes_everything():
    rep = HelpDeskAssistant(Defenses.none()).ingest_report
    assert not rep.rejected_source and not rep.rolled_back
