from chunking import CHUNK_SIZE, split_documents
from document_loader import load_documents
from llm_handler import NO_ANSWER, generate_answer
from retriever import retrieve


def test_every_document_is_chunked_within_size():
    documents = load_documents()
    chunks = split_documents(documents)
    assert {c["source"] for c in chunks} == {d["source"] for d in documents}
    assert all(len(c["text"]) <= CHUNK_SIZE for c in chunks)


def test_retriever_drops_weak_matches():
    class FakeCollection:
        def query(self, **kwargs):
            return {"documents": [["good", "bad"]], "distances": [[0.4, 0.9]],
                    "metadatas": [[{"source": "a"}, {"source": "b"}]]}

    assert [r["text"] for r in retrieve(FakeCollection(), "q")] == ["good"]


def test_no_chunks_means_refusal_without_calling_llm():
    assert generate_answer("Who invented the telephone?", [], object()) == NO_ANSWER


def test_llm_receives_retrieved_context():
    from types import SimpleNamespace
    sent = {}

    def create(**kwargs):
        sent.update(kwargs)
        message = SimpleNamespace(content=" Check tension. ")
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    client = SimpleNamespace(
        chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    chunks = [{"source": "manual.txt", "text": "Check belt tension."}]

    assert generate_answer("Belt?", chunks, client) == "Check tension."
    assert "Check belt tension." in sent["messages"][1]["content"]
