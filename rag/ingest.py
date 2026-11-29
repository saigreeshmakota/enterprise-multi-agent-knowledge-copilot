
from pathlib import Path

from rag.document_loader import load_pdf, load_txt
from rag.text_chunker import split_text
from rag.embeddings import EmbeddingGenerator
from rag.vector_store import VectorStore


def ingest_document(file_path: str) -> list[str]:
    """Load, chunk, embed, and store a PDF or TXT document."""

    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".pdf":
        pages = load_pdf(str(path))
    elif extension == ".txt":
        pages = load_txt(str(path))
    else:
        raise ValueError(f"Unsupported file format: {extension}")

    chunks = []
    metadatas = []

    for page_data in pages:
        page_chunks = split_text(page_data["content"])

        for chunk_number, chunk in enumerate(page_chunks):
            chunks.append(chunk)

            metadatas.append({
                "source": path.name,
                "page": page_data["page"],
                "chunk": chunk_number
            })

    if not chunks:
        raise ValueError(f"No text chunks generated from {path.name}")

    embedder = EmbeddingGenerator()
    embeddings = embedder.generate_embeddings(chunks)

    vector_store = VectorStore()

    ids = vector_store.add_documents(
        chunks=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"Successfully ingested: {path.name}")
    print(f"Chunks stored: {len(ids)}")

    return ids


def ingest_all_documents(directory: str = "data/documents") -> None:
    """Ingest every supported PDF and TXT document."""

    documents_dir = Path(directory)

    if not documents_dir.exists():
        raise FileNotFoundError(
            f"Documents directory not found: {directory}"
        )

    files = sorted(
        list(documents_dir.glob("*.pdf"))
        + list(documents_dir.glob("*.txt"))
    )

    if not files:
        print("No PDF or TXT documents found.")
        return

    for file_path in files:
        ingest_document(str(file_path))


if __name__ == "__main__":
    ingest_all_documents()
