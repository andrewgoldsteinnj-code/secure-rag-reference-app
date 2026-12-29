# Next

- Repeat the llama3.2 run 5 to 10 times per cell (different seeds) to get rates instead of single answers, and try a second local model. Rewrite A8's planted instruction a few ways to see whether llama3.2 ever renders the image.
- Add an eval harness task that imports these attack cases, so the harness can score any model on them.
- Close A4: alert when an edit changes a phone number, email address or URL on any page, or route all edits by accounts without MFA to review.
- Retrieval-time authorization check against the wiki's live permissions, so a revoked permission takes effect before the next re-index.
- Paraphrased questions, so retrieval is harder (same gap the eval harness lists).
- Embeddings retrieval, if a dependency is approved, plus an embedding-specific poisoning test.
- A short demo video: the same question with defenses off and on, then the retrieval log answering inject 3.
