"""Ask the LLM to answer using only the retrieved chunks."""
import os

NO_ANSWER = "The knowledge base does not contain enough information to answer this."

SYSTEM_PROMPT = f"""You are an industrial maintenance assistant.
Answer using ONLY the context given. Do not use outside knowledge.
If the context does not answer the question, reply exactly:
{NO_ANSWER}
Mention the source file names you used."""


def create_client():
    """Return an LLM client, or None when no API key is configured."""
    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        return None
    from openai import OpenAI
    base_url = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
    return OpenAI(api_key=api_key, base_url=base_url, timeout=30)


def generate_answer(question: str, chunks: list[dict], client) -> str:
    # Nothing relevant was retrieved: refuse without calling the LLM.
    if not chunks:
        return NO_ANSWER
    if client is None:
        return "LLM_API_KEY is not set, so only the retrieved chunks are shown."

    context = "\n\n".join(f"[{c['source']}]\n{c['text']}" for c in chunks)
    try:
        response = client.chat.completions.create(
            model=os.getenv("LLM_MODEL", "openai/gpt-oss-20b"),
            temperature=0,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",
                 "content": f"Context:\n{context}\n\nQuestion: {question}"},
            ],
        )
    except Exception as error:  # network or rate limit
        return f"LLM request failed: {type(error).__name__}"
    return response.choices[0].message.content.strip()
