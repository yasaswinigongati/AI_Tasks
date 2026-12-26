# Architecture

## Task 1

```mermaid
flowchart LR
  A[Complaint] --> B{LLM available and reply valid?}
  B -- yes --> C[LLM result]
  B -- no --> D[Keyword rules]
  C --> E[Pydantic validation]
  D --> E
  E --> F[(SQLite)]
  F --> G[JSON output]
```

## Task 4

```mermaid
flowchart LR
  A[Documents] --> B[Chunks] --> C[Embeddings] --> D[(ChromaDB)]
  Q[Question] --> D
  D --> E{Similarity 0.30 or more?}
  E -- no --> R[Refuse]
  E -- yes --> L[LLM with context] --> O[Answer and logs]
```
