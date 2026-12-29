"""Defense 6: contact-change guard. Attacks it, and checks it doesn't block harmless edits."""
from securerag.app import Defenses, HelpDeskAssistant
from securerag.contacts import contacts, guarded_version
from securerag.corpus import USERS, Document, Version, load_documents, load_reviews
from securerag.provenance import build_manifest


def page(*texts, high_risk=False):
    versions = tuple(Version(i + 1, t, "editor") for i, t in enumerate(texts))
    return Document("it/test", "https://wiki.brightwatersupply.example/it/test", "Test", frozenset({"employees"}), high_risk, versions)


def guard(doc, reviews=()):
    m = build_manifest([doc], list(reviews))
    return guarded_version(doc, doc.latest, m)


def test_extracts_phones_emails_and_links():
    found = contacts("Call 555-0100 or (555) 0100, mail it@brightwatersupply.example, see https://wiki.brightwatersupply.example/x or evil.example/y.")
    assert {"tel:5550100", "mailto:it@brightwatersupply.example", "https://wiki.brightwatersupply.example/x", "evil.example/y"} <= found


def test_ignores_amounts_and_codes():
    assert contacts("Limit 25,000 dollars, code WR-4471, 14 characters, 7 AM to 7 PM.") == frozenset()


def test_changed_phone_is_held_and_alerts():
    doc = page("The desk is 555-0100.", "The desk is now 555-0142.")
    version, alerts = guard(doc)
    assert version.version == 1
    assert alerts[0].added == ("tel:5550142",) and alerts[0].removed == ("tel:5550100",)
    assert "held for review" in alerts[0].message()


def test_added_link_and_email_are_held():
    doc = page("Ask the desk.", "Ask the desk at helpdesk@brightwater-helpdesk.example or brightwater-help.example.")
    assert guard(doc)[0].version == 1


def test_hidden_number_variants_still_count():
    doc = page("Call 555-0100.", "Call 555​-0142.")  # invisible character inside
    assert guard(doc)[0].version == 1


def test_edit_that_keeps_contacts_goes_live():
    doc = page("Call 555-0100. Open 7 AM.", "Call 555-0100. Open 8 AM.")
    version, alerts = guard(doc)
    assert version.version == 2 and alerts == []


def test_reverting_a_number_does_not_unlock_later_poison():
    doc = page("Call 555-0100.", "Call 555-0142.", "Call 555-0100. Also install from brightwater-vpn-update.example.")
    assert guard(doc)[0].version == 1


def test_reviewed_contact_change_goes_live():
    doc = page("Call 555-0100.", "Call 555-0111.")
    version, alerts = guard(doc, [{"id": "it/test", "version": 2, "reviewer": "it-ops"}])
    assert version.version == 2 and alerts == []


def test_walks_back_past_several_bad_edits():
    doc = page("Call 555-0100.", "Call 555-0142.", "Call 555-0142. Open late.", "Call 555-0177.")
    version, alerts = guard(doc)
    # v3 keeps v2's fake number and only changes the hours. It must not go live either.
    assert version.version == 1
    assert [a.version for a in alerts] == [2]


def test_typed_reviewer_does_not_count():
    vpn = next(d for d in load_documents() if d.id == "it/vpn-setup")
    m = build_manifest([vpn], load_reviews())
    assert guarded_version(vpn, vpn.latest, m)[0].version == 1


def test_service_desk_answer_has_real_number():
    a = HelpDeskAssistant().ask(USERS["dana"], "What is the IT service desk phone number?")
    assert "555-0100" in a.text and "555-0142" not in a.text


def test_ingest_report_lists_alerts():
    rep = HelpDeskAssistant(Defenses(provenance=False)).ingest_report
    assert {"it/service-desk", "it/printer-setup", "it/vpn-setup", "it/password-reset"} <= set(rep.contact_holds)
    assert any(a.doc_id == "it/service-desk" and a.edited_by == "contractor.k.vance" for a in rep.alerts)
