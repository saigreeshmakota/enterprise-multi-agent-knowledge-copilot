from sentence_transformers import SentenceTransformer


class EmbeddingGenerator:

    def __init__(self):
        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2"
        )

    def generate_embeddings(self, texts: list[str]):
        if not texts:
            raise ValueError("Text list cannot be empty.")

        embeddings = self.model.encode(texts)

        return embeddings