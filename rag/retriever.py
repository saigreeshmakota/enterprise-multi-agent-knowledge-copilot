
from rag.embeddings import EmbeddingGenerator
from rag.vector_store import VectorStore


class DocumentRetriever:

    def __init__(self, similarity_threshold: float = 0.55):
        self.embedding_generator = EmbeddingGenerator()
        self.vector_store = VectorStore()
        self.similarity_threshold = similarity_threshold

    def retrieve(self, question: str, top_k: int = 3) -> list[dict]:
        """Retrieve relevant document chunks for a question."""

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        query_embedding = self.embedding_generator.generate_embeddings(
            [question]
        )[0]

        results = self.vector_store.search(
            query_embedding,
            n_results=top_k
        )

        if not results or not results.get("documents"):
            return []

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        relevant_results = []

        for document, metadata, distance in zip(
            documents, metadatas, distances
        ):
            if distance <= self.similarity_threshold:
                relevant_results.append({
                    "content": document,
                    "metadata": metadata,
                    "source": metadata.get("source", "unknown"),
                    "page": metadata.get("page"),
                    "distance": distance
                })

        return relevant_results
