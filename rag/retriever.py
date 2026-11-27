
from rag.embeddings import EmbeddingGenerator
from rag.vector_store import VectorStore


class DocumentRetriever:

    def __init__(self):
        self.embedding_generator = EmbeddingGenerator()
        self.vector_store = VectorStore()

    def retrieve(self, question: str, top_k: int = 3):

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        query_embedding = self.embedding_generator.generate_embeddings(
            [question]
        )[0]

        results = self.vector_store.search(
            query_embedding,
            n_results=top_k
        )

        retrieved_documents = []
        similarity_threshold = 0.5

        if results:
            for i, document in enumerate(results["documents"][0]):

                distance = results["distances"][0][i]

                if distance > similarity_threshold:
                    continue

                retrieved_documents.append({
                    "content": document,
                    "metadata": results["metadatas"][0][i],
                    "source": results["metadatas"][0][i]["source"],
                    "page": results["metadatas"][0][i]["page"],
                    "distance": distance
                })

        return retrieved_documents
