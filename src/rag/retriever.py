from typing import Any

from src.database.vector_store import VectorStore
from src.rag.embedding_manager import EmbeddingManager


class Retriever:
    """
    Retrieve relevant personal knowledge from ChromaDB.
    """

    def __init__(self, top_k: int = 5):
        self.top_k = top_k
        self.embedding_manager = EmbeddingManager()
        self.vector_store = VectorStore()

    def retrieve(self, query: str) -> list[dict[str, Any]]:
        """
        Convert the visitor's question into an embedding
        and retrieve the most relevant document chunks.
        """

        if not query or not query.strip():
            raise ValueError("Search query cannot be empty.")

        # Generate query embedding
        query_embedding = self.embedding_manager.generate_embedding(query.strip())

        # Search ChromaDB
        results = self.vector_store.search(
            query_embedding=query_embedding, top_k=self.top_k
        )

        if not results:
            print("No relevant information found.")
            return []

        print(f"Retrieved {len(results)} relevant chunks.")

        return results

    def get_context(self, query: str) -> str:
        """
        Combine retrieved chunks into context for the LLM.
        """

        results = self.retrieve(query)

        if not results:
            return ""

        context_parts = []

        for index, result in enumerate(results, start=1):
            source = result.get("metadata", {}).get("source", "Unknown source")

            content = result.get("content", "")

            context_parts.append(f"Source {index}: {source}\n{content}")

        return "\n\n".join(context_parts)


if __name__ == "__main__":
    retriever = Retriever(top_k=5)

    question = input("Ask about Abrar: ")

    context = retriever.get_context(question)

    if context:
        print("\nRetrieved Context:\n")
        print(context)
    else:
        print("\nNo matching information was found.")
