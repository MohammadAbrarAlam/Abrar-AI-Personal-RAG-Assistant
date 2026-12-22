import os
from typing import Any

from langchain_text_splitters import RecursiveCharacterTextSplitter


class DocumentSplitter:
    """
    Split personal knowledge documents into smaller chunks.
    """

    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 150):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
            length_function=len,
        )

    def split_documents(
        self, documents: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """
        Split loaded documents while preserving their metadata.
        """

        chunks = []

        for document in documents:
            content = document.get("content", "").strip()
            metadata = document.get("metadata", {})

            if not content:
                continue

            text_chunks = self.splitter.split_text(content)

            for index, text in enumerate(text_chunks):
                chunks.append(
                    {"content": text, "metadata": {**metadata, "chunk_index": index}}
                )

        print(f"Total chunks created: {len(chunks)}")

        return chunks


def split_documents(documents: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Convenience function for the RAG pipeline.
    """

    splitter = DocumentSplitter(
        chunk_size=int(os.getenv("CHUNK_SIZE", "800")),
        chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "150")),
    )

    return splitter.split_documents(documents)


if __name__ == "__main__":
    sample_documents = [
        {
            "content": (
                "Mohammad Abrar Alam completed his B.Tech in "
                "Computer Science and Engineering. He is interested "
                "in Data Analytics, Generative AI and Python development."
            ),
            "metadata": {"source": "sample_profile.md", "file_type": ".md"},
        }
    ]

    splitter = DocumentSplitter()

    results = splitter.split_documents(sample_documents)

    for chunk in results:
        print("\nChunk:")
        print(chunk["content"])
        print("Metadata:", chunk["metadata"])
