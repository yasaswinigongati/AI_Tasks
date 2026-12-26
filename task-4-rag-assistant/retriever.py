"""Find the chunks most similar to a question."""

TOP_K = 3
# Cosine similarity below this is treated as unrelated. The value was chosen by
# trying sample questions on these documents; re-check it if documents change.
MIN_SIMILARITY = 0.30


def retrieve(collection, question: str, top_k=TOP_K,
             min_similarity=MIN_SIMILARITY) -> list[dict]:
    found = collection.query(query_texts=[question], n_results=top_k)
    results = []
    for text, metadata, distance in zip(
            found["documents"][0], found["metadatas"][0], found["distances"][0]):
        similarity = round(1 - distance, 3)  # cosine distance -> similarity
        if similarity >= min_similarity:
            results.append({"source": metadata["source"],
                            "similarity": similarity, "text": text})
    return results
