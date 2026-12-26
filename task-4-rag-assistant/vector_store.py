"""Embeddings and storage in ChromaDB.

The embedding model is all-MiniLM-L6-v2. It runs locally and is free. ChromaDB
downloads it once (about 80 MB) on first use. Documents and questions must use
the same model, so both go through this collection.
"""
from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

DB_DIR = Path(__file__).parent / "vector_db"
NAME = "maintenance_documents"


def build_index(chunks: list[dict], db_dir=DB_DIR):
    """Rebuild the collection so edited or deleted documents never linger."""
    client = chromadb.PersistentClient(path=str(db_dir))
    if NAME in [collection.name for collection in client.list_collections()]:
        client.delete_collection(NAME)
    collection = client.create_collection(
        NAME, embedding_function=DefaultEmbeddingFunction(),
        configuration={"hnsw": {"space": "cosine"}})
    collection.add(
        ids=[chunk["id"] for chunk in chunks],
        documents=[chunk["text"] for chunk in chunks],
        metadatas=[{"source": chunk["source"]} for chunk in chunks])
    return collection
