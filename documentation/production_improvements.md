# Production improvements

## Task 1
- REST API with authentication and audit logs.
- Human review for `High` and `Unknown` complaints.
- A labelled complaint set to measure accuracy of LLM and rules.
- PostgreSQL, structured logging and retries with backoff.

## Task 4
- Load PDFs and keep page numbers for citations.
- Incremental indexing and document versioning.
- A question set with expected sources to tune chunk size and threshold.
- Re-ranking and hybrid keyword plus vector search.
- Check that answers are supported by the retrieved text.
