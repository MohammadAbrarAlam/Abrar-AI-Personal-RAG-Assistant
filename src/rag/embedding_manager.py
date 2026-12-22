import os

from dotenv import load_dotenv
from google import genai

load_dotenv()


class EmbeddingManager:
    """Generate text embeddings using Google's Gemini embedding model."""

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError(
                "Gemini API key not found. Add GEMINI_API_KEY to your .env file."
            )

        self.client = genai.Client(api_key=api_key)
        self.model_name = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")

    def generate_embedding(self, text: str) -> list[float]:
        if not text or not text.strip():
            raise ValueError("Text cannot be empty.")

        response = self.client.models.embed_content(
            model=self.model_name,
            contents=text.strip(),
        )
        if not response.embeddings or not response.embeddings[0].values:
            raise ValueError("The embedding service returned no embedding.")

        return list(response.embeddings[0].values)

    def generate_embeddings(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        embeddings = []
        for text in texts:
            embeddings.append(self.generate_embedding(text))
        return embeddings
