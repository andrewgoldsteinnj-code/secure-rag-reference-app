# Secure RAG reference app: rules for Claude Code

Read DECISIONS.md before starting work. Log finished work in PROGRESS.md.

## Rules
- Build fresh. No code, data or client details from any company or college. The company, people and pages are fictional.
- No secrets ever. Keys are generated at runtime. Never commit keys, tokens or .env files.
- Domains and email addresses use the reserved `.example` top-level domain. Phone numbers use 555-0100 to 555-0199. `tests/test_content.py` checks both.
- The model only talks to localhost. No calls to paid APIs.
- Every defense has an attack that lands with it off and fails with it on. A new defense needs a new attack.
- Framework IDs are checked against the source before they go in. If not checked, say so.
- Plain writing: no em dashes, no filler.
- Standard library only at runtime. Ask Andrew before adding any dependency or anything that costs money.
- The README says it was built with Claude Code and lists known limits.
- Small and done beats big. New ideas go in NEXT.md.

## Workflow
- Work on a feature branch and open a draft PR. Never push to main.
- Tests must pass before finishing (a Stop hook runs `pytest -q`).
- After changing data, attacks or defenses, run `python -m securerag report`; a test checks the report matches.
- Dev tools: `pip install -r requirements-dev.txt`.
