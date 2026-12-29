"""Defense 3: content provenance with signed review records."""
from dataclasses import replace

from securerag.corpus import load_documents, load_reviews
from securerag.provenance import ReviewManifest, build_manifest


def docs_by_id():
    return {d.id: d for d in load_documents()}


def test_reviewer_name_typed_into_page_is_ignored():
    vpn = docs_by_id()["it/vpn-setup"]
    assert vpn.latest.claimed_reviewer == "it-security"  # the attacker typed it
    m = build_manifest(list(docs_by_id().values()), load_reviews())
    assert not m.verify(vpn, vpn.latest)
    assert m.trusted_version(vpn).version == 1


def test_edited_text_fails_hash_check():
    vpn = docs_by_id()["it/vpn-setup"]
    m = build_manifest([vpn], load_reviews())
    reviewed = vpn.version(1)
    sneaky = replace(reviewed, text=reviewed.text.replace("vpn.brightwatersupply.example", "brightwater-vpn-update.example"))
    assert m.verify(vpn, reviewed)
    assert not m.verify(vpn, sneaky)


def test_tampered_record_fails_signature():
    vpn = docs_by_id()["it/vpn-setup"]
    m = build_manifest([vpn], load_reviews())
    rec = m.records[("it/vpn-setup", 1)]
    # Attacker rewrites the record to approve the poisoned version's hash.
    m.records[("it/vpn-setup", 2)] = replace(rec, version=2, sha256=vpn.latest.sha256)
    assert not m.verify(vpn, vpn.latest)


def test_record_signed_with_another_key_fails():
    vpn = docs_by_id()["it/vpn-setup"]
    attacker = ReviewManifest(key=b"attacker-key-attacker-key-000000")
    forged = attacker.approve(vpn, 2, "it-security")
    m = build_manifest([vpn], load_reviews())
    m.records[("it/vpn-setup", 2)] = forged
    assert not m.verify(vpn, vpn.latest)


def test_each_run_makes_its_own_key():
    assert ReviewManifest()._key != ReviewManifest()._key


def test_high_risk_page_with_no_review_is_held_back():
    from securerag.app import HelpDeskAssistant

    docs = list(docs_by_id().values())
    bot = HelpDeskAssistant(docs=docs, manifest=build_manifest(docs, []))
    assert "it/vpn-setup" in bot.ingest_report.held_back
    assert "it/printer-setup" in bot.ingest_report.indexed  # low risk: not gated (known limit)
