
from pathlib import Path

from rag.document_loader import load_pdf
from rag.text_chunker import split_text
from rag.embeddings import EmbeddingGenerator
from rag.vector_store import VectorStore


def ingest_pdf(file_path: str):

    pdf_path = Path(file_path)

    print(f"\nProcessing PDF: {pdf_path.name}")

    # Step 1: Extract text page by page
    print("\n1. Extracting text...")
    pages = load_pdf(str(pdf_path))

    # Step 2: Split each page into chunks
    print("\n2. Splitting text into chunks...")

    chunks = []
    metadatas = []

    for page in pages:

        page_chunks = split_text(page["content"])

        for chunk in page_chunks:

            chunks.append(chunk)

            metadatas.append({
                "source": pdf_path.name,
                "page": page["page"],
                "chunk": len(chunks) - 1
            })

    # Step 3: Generate embeddings
    print("\n3. Generating embeddings...")
    embedding_generator = EmbeddingGenerator()
    embeddings = embedding_generator.generate_embeddings(chunks)

    # Step 4: Store in ChromaDB
    print("\n4. Storing documents in ChromaDB...")
    vector_store = VectorStore()

    ids = vector_store.add_documents(
        chunks,
        embeddings,
        metadatas
    )

    print("\nPDF ingestion completed successfully!")
    print(f"Document: {pdf_path.name}")
    print(f"Pages processed: {len(pages)}")
    print(f"Chunks created: {len(chunks)}")
    print(f"Chunks stored: {len(ids)}")

    return ids


if __name__ == "__main__":
    ingest_pdf("data/documents/hr_policy.pdf")
