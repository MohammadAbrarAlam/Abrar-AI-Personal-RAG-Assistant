import os
from pathlib import Path
from typing import Any

import chromadb
from chromadb.api.types import Metadata, PyEmbedding


class VectorStore:
    """Persistent ChromaDB wrapper for personal knowledge chunks."""

    def __init__(self, persist_directory: str | None = None):
        configured_path = persist_directory or os.getenv(
            "CHROMA_DB_PATH",
            "./chroma_db",
        )
        path = Path(configured_path)
        path.mkdir(parents=True, exist_ok=True)

        self.client = chromadb.PersistentClient(path=str(path))
        self.collection = self.client.get_or_create_collection(
            name="abrar_personal_knowledge"
        )

    def add_documents(
        self,
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict[str, Any]],
    ) -> None:
        if not texts:
            return
        if len(texts) != len(embeddings) or len(texts) != len(metadatas):
            raise ValueError("Texts, embeddings, and metadata counts must match.")

        ids = [f"chunk-{index}" for index in range(len(texts))]
        chroma_embeddings: list[PyEmbedding] = [embedding for embedding in embeddings]
        chroma_metadatas: list[Metadata] = [
            dict(metadata) for metadata in metadatas
        ]
        self.collection.upsert(
            ids=ids,
            documents=texts,
            embeddings=chroma_embeddings,
            metadatas=chroma_metadatas,
        )

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
    ) -> list[dict[str, Any]]:
        if top_k <= 0:
            return []
        if self.collection.count() == 0:
            return []

        response = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self.collection.count()),
        )
        documents = response.get("documents")
        metadatas = response.get("metadatas")
        if not documents or not metadatas or not documents[0] or not metadatas[0]:
            return []

        return [
            {"content": content, "metadata": metadata or {}}
            for content, metadata in zip(documents[0], metadatas[0])
        ]
