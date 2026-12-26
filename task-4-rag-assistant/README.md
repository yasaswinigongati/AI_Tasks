# Task 4: Retrieval-Based AI Assistant (RAG)

## Run

    pip install -r requirements.txt
    cp .env.example .env                 # Windows: copy .env.example .env
    python main.py "Why is the conveyor belt vibrating?"
    python main.py --file sample_inputs/questions.txt
    python main.py                       # interactive

The first run downloads the embedding model (about 80 MB).

## Test

    python -m pytest

## Pipeline

`document_loader.py` -> `chunking.py` -> `vector_store.py` (embed and store) ->
`retriever.py` -> `llm_handler.py`

- **Documents:** five self-created maintenance text files.
- **Chunking:** 400 characters, 50 overlap, split on paragraphs first.
- **Embeddings:** all-MiniLM-L6-v2, local and free.
- **Vector database:** ChromaDB with cosine distance, rebuilt at start-up.
- **Retrieval:** top 3, keeping only similarity of 0.30 or higher.
- **Grounding:** the prompt allows only the retrieved context. If nothing
  passes the threshold, the app refuses without calling the LLM.
- **Logging:** question, chunks, scores and answer are appended to
  `logs/retrieval_logs.jsonl`.

## Sample output

`sample_outputs/llm_output.txt` holds LLM answers with retrieved chunks.
`sample_outputs/retrieval_output.txt` shows retrieval without an LLM key.