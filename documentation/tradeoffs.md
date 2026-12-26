# Trade-offs

| Decision | Alternative | Why | Cost of the choice |
| --- | --- | --- | --- |
| Groq free tier | Paid API, local LLM | Free and no local hardware | Rate limits, needs internet |
| OpenAI-compatible client | Provider SDK | Provider can be changed in `.env` | Provider-specific features unused |
| LLM with rule fallback | LLM only | Still works when the API fails | Two sets of logic to maintain |
| SQLite | PostgreSQL | No server to run | Poor for many concurrent writers |
| all-MiniLM-L6-v2 | Hosted embeddings | Free and local | Weaker on long or technical text |
| ChromaDB | Pinecone, FAISS | Local, stores text and metadata | Not built for large scale |
| Plain Python pipeline | LangChain chains | Each step is visible and testable | LangChain used only for splitting |
| Similarity threshold | Prompt only | Refuses off-topic questions reliably | Needs tuning; may drop valid matches |
| Rebuild index at start | Incremental updates | Never stale | Slow with many documents |
