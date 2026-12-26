"""Read every .txt file in the documents folder."""
from pathlib import Path

DOCUMENTS_DIR = Path(__file__).parent / "documents"


def load_documents(folder=DOCUMENTS_DIR) -> list[dict]:
    documents = [
        {"source": path.name, "text": path.read_text(encoding="utf-8")}
        for path in sorted(Path(folder).glob("*.txt"))
    ]
    if not documents:
        raise FileNotFoundError(f"No .txt documents found in {folder}")
    return documents
