"""Command line entry point.

python main.py                                interactive mode
python main.py "Why is the belt vibrating?"   single question
python main.py --file FILE                    one question per line
"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from chunking import split_documents
from document_loader import load_documents
from llm_handler import create_client, generate_answer
from retriever import retrieve
from vector_store import build_index

LOG_FILE = Path(__file__).parent / "logs" / "retrieval_logs.jsonl"


def answer(question: str, collection, client) -> None:
    chunks = retrieve(collection, question)
    reply = generate_answer(question, chunks, client)

    print(f"\nQuestion: {question}\n\nRetrieved chunks:")
    if not chunks:
        print("  (none above the similarity threshold)")
    for number, chunk in enumerate(chunks, 1):
        print(f"\n  {number}. {chunk['source']} "
              f"(similarity {chunk['similarity']})\n  {chunk['text']}")
    print(f"\nAnswer: {reply}\n" + "-" * 60)

    LOG_FILE.parent.mkdir(exist_ok=True)
    entry = {"time": datetime.now(timezone.utc).isoformat(),
             "question": question, "retrieved": chunks, "answer": reply}
    with LOG_FILE.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Maintenance RAG assistant")
    parser.add_argument("question", nargs="?")
    parser.add_argument("--file", help="text file with one question per line")
    args = parser.parse_args()

    load_dotenv()
    collection = build_index(split_documents(load_documents()))
    client = create_client()

    if args.file:
        with open(args.file, encoding="utf-8") as handle:
            for line in filter(str.strip, handle):
                answer(line.strip(), collection, client)
    elif args.question and args.question.strip():
        answer(args.question.strip(), collection, client)
    else:
        while question := input("\nQuestion (blank to quit): ").strip():
            answer(question, collection, client)


if __name__ == "__main__":
    main()
