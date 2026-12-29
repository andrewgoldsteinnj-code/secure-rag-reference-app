# Security

This repo is a teaching app over fictional data. It makes no network calls in CI. The optional Ollama client only talks to a model on this machine.

## Reporting a problem
Please don't open a public issue for a security problem. Once the repo is public, use GitHub's "Report a vulnerability" button on the Security tab. A way around one of the defenses counts, and is welcome as a new attack case.

## What CI blocks
- A secret in any commit (gitleaks, full history).
- A failed attack, defense, content or repo hygiene test (pytest).

## Adding a dependency
Ask Andrew first (CLAUDE.md). Then check that the package exists on PyPI under this exact name, is maintained, has an OSI-approved license that fits an MIT repo, and is pinned.
