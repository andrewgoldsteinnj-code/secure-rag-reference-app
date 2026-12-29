# Progress

## 2026-12-29: fresh copy
- This repo starts from one commit that copies the Dec 6 build plus the Dec 29 README correction, taken from an earlier private repo. The code, data, tests and results are unchanged.
- Wording changes: the LICENSE holder is Andrew Goldstein, the README and the matching `CLAUDE.md` rule no longer say "reviewed by", and `DECISIONS.md` D1 no longer points to a private tracker.
- `DECISIONS.md` D3 describes how the earlier repo was created. This one was created empty and its first commit is the copy.

## 2026-12-06: first real-model run
- `python -m securerag run-model` runs every attack and four normal questions against a local Ollama model and writes a dated report.
- llama3.2 3B on CPU: 6 of 8 attacks reached the user with no defenses; with all defenses on, all 8 blocked, same as the scripted model. All four normal questions answered correctly with defenses on.

## 2026-12-06: A4 closed
- Contact-change guard: an edit that changes a phone number, email or link on any page is held for review and raises an alert. All 8 attacks now blocked with every defense on (scripted and llama3.2).
- Found and fixed a bypass in the first version of the guard (a follow-up edit that kept the fake number). 133 tests.

## 2026-12-05: v0.1
- Pipeline: source allowlist, TF-IDF retrieval with per-user authorization, signed content provenance, output link filter, retrieval log. Each behind a switch.
- Fictional wiki (11 pages, two outside or lookalike sources) and review records.
- Eight attacks from tabletop scenario 3 and two more for authorization and image exfiltration. Generated report: 7 of 8 blocked with all defenses on; A4 is a documented gap.
- 114 tests. Repo template from the tabletop pack (CI, gitleaks, hygiene tests, Stop hook).
- Not done: a real-model run. Installing Ollama was blocked in the build session, so the Ollama client is written and unit-tested but has not been run.

## 2026-12-29: README corrections
- The "Layering matters" paragraph said A8 (the image that leaks the release code) is stopped only by the link filter. The code, its test (`stopped_by`) and the committed attack report all show the contact-change guard stops it too, on its own; the paragraph dated from before D11. It now lists which defenses stop each attack, read from `stopped_by` and the report table.
- Rechecked the OWASP names and AML.T0070 against the current OWASP page and ATLAS release 2026.12. No change was needed. No code, data or result changed.
