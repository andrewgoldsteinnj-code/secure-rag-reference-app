# Decisions

## D1: build the secure RAG idea as the code half of tabletop scenario 3 (Dec 5)
The secure RAG reference app (permission-aware retrieval, link and image exfiltration defenses) was picked on Dec 5 from a list of portfolio options, paired with tabletop scenario 3 and the eval harness retrieval benchmark. Same fictional company (Brightwater Supply Co.) and `.example` domains as the tabletop, so a facilitator can show the attack and the control.

## D2: secure repo template carried over from the tabletop pack (tabletop D2, lab D13)
CODEOWNERS on `.github/`, `tests/` and `.claude/`; Actions pinned to commit SHAs; read-only workflow token; Dependabot for pip and Actions; gitleaks as a pinned, checksum-verified binary; a Stop hook that runs `pytest -q`. `tests/test_repo_hygiene.py` checks the pins, the token and CODEOWNERS. No OSV job: there are no runtime dependencies.

## D3: the repo was created with GitHub's auto-init README on main (Dec 5)
A pull request needs a base branch. Creating the repo with `auto_init` gave main one commit (a two-line README) without anyone pushing to main. All real content arrives through the draft PR. Branch rules on main wait until the repo goes public.

## D4: a scripted worst-case model by default, Ollama optional
CI must cost nothing and give the same answer every run. The scripted model copies retrieved text and obeys planted instructions, so each attack provably lands with its defense off. A real model is less predictable in both directions, which is a separate question (NEXT.md). The Ollama client uses only `urllib`, refuses non-local hosts, and sets `num_ctx` because of the eval harness v0.2 truncation finding.

## D5: provenance trusts the review service, never the page
Anyone who can edit a page can also type "reviewed by it-security" into it, and the poisoned VPN page does. Review records live in a separate file standing in for a separate system, and the app signs them with an HMAC key generated at start-up (no key in the repo). An unreviewed edit to a high-risk page falls back to the last reviewed version instead of disappearing, so staff still get the right answer.

## D6: only high-risk pages need review
A 2,000-page wiki where anyone can edit can't review every change. Pages about credentials, payments and software installs are flagged `high_risk`, matching scenario 3's "what good looks like." The cost was A4 (a fake phone number on a low-risk page), closed on Dec 6 by D11.

## D7: authorization filters before ranking
Filtering after the top-k is chosen leaks in two ways: a hidden page can push out useful ones, and a careless implementation cites it. Filtering first means restricted pages are never scored. A test checks the contractor still gets useful results.

## D8: the link filter removes every image
Images load by themselves when the chat renders them, which makes them the easiest exfiltration path (the A8 attack). A help desk answer doesn't need images. Allowing images from the company's own domain would depend on that domain having no open redirect, which this repo can't check.

## D9: attack report is generated and checked
`python -m securerag report` writes `results/attack-report.md` from the code. A test fails if the committed file differs, so the README's numbers can't drift from what the code does.

## D10: real-model reports are dated and not checked by a test (Dec 6)
A real model's answers can change with the model version, the Ollama version and the hardware, so `results/<date>-<model>.md` is a record of one run, with its settings in the header. Only the scripted report is checked against the code (D9). The run talks only to Ollama on 127.0.0.1.

## D11: contact-change guard on every page (Dec 6, asked for by Andrew)
Closes A4. Reviewing every edit doesn't scale (D6), but edits that change how staff reach someone (phone numbers, emails, links) are a small share and the ones an attacker needs. They are held for the review service on every page, high-risk or not, and raise an alert. The walk goes forward from the first or last reviewed version and stops at the first unreviewed change. A first version that walked back from the newest edit was bypassable: a follow-up edit that kept the fake number looked like "no change" and went live. A test now covers that case. Amounts, codes and times are ignored because a phone match needs at least 7 digits.
