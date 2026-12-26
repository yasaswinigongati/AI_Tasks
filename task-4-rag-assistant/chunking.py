"""Split documents into small overlapping chunks."""
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Each section in the documents is under 400 characters, so one chunk usually
# holds one topic. The overlap keeps context if a longer section is split.
CHUNK_SIZE = 400
CHUNK_OVERLAP = 50


def split_documents(documents: list[dict]) -> list[dict]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    chunks = []
    for document in documents:
        for number, text in enumerate(splitter.split_text(document["text"])):
            chunks.append({"id": f"{document['source']}-{number}",
                           "source": document["source"], "text": text})
    return chunks
