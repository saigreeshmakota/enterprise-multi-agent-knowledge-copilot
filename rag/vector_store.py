import chromadb
import uuid


class VectorStore:

    def __init__(self):
        self.client = chromadb.PersistentClient(
            path="data/chroma_db"
        )

        self.collection = self.client.get_or_create_collection(
            name="company_documents",
            metadata={"hnsw:space": "cosine"}
        )

    def add_documents(
        self,
        chunks: list[str],
        embeddings,
        metadatas: list[dict] | None = None
    ):

        if not chunks:
            raise ValueError("Chunks cannot be empty.")

        if len(chunks) != len(embeddings):
            raise ValueError("Chunks and embeddings must have equal lengths.")

        if metadatas is None:
            metadatas = [{"source": "unknown"} for _ in chunks]

        if len(chunks) != len(metadatas):
            raise ValueError("Chunks and metadata must have equal lengths.")

        sources = list(set(
            metadata["source"] for metadata in metadatas
        ))

        for source in sources:
            self.collection.delete(
                where={"source": source}
            )

        ids = [
            f"{metadatas[index]['source']}_{index}"
            for index in range(len(chunks))
        ]

        self.collection.add(
            ids=ids,
            documents=chunks,
            embeddings=embeddings.tolist(),
            metadatas=metadatas
        )

        return ids

    def search(self, query_embedding, n_results: int = 3):

        if self.collection.count() == 0:
            return []

        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=min(n_results, self.collection.count()),
            include=["documents", "metadatas", "distances"]
        )

        return results
    def delete_by_source(self, source: str):
        self.collection.delete(
         where={"source": source}
     )

    def search(self, query_embedding, n_results: int = 3):

        if self.collection.count() == 0:
            return []

        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=min(n_results, self.collection.count()),
            include=["documents", "metadatas", "distances"]
        )

        return results

    def delete_by_source(self, source: str):

        self.collection.delete(
            where={"source": source}
        )