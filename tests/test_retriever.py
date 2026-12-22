from unittest.mock import MagicMock, patch

import pytest

from src.rag.retriever import Retriever


@pytest.fixture
def retriever():
    """
    Create a Retriever with mocked dependencies.
    """

    with (
        patch("src.rag.retriever.EmbeddingManager") as mock_embedding,
        patch("src.rag.retriever.VectorStore") as mock_vector_store,
    ):
        instance = Retriever(top_k=5)

        instance.embedding_manager = mock_embedding.return_value
        instance.vector_store = mock_vector_store.return_value

        yield instance


def test_retriever_initialization(retriever):
    """
    Verify that Retriever initializes correctly.
    """

    assert retriever.top_k == 5
    assert retriever.embedding_manager is not None
    assert retriever.vector_store is not None


def test_empty_query(retriever):
    """
    Empty queries should raise ValueError.
    """

    with pytest.raises(ValueError, match="Search query cannot be empty"):
        retriever.retrieve("")


def test_whitespace_query(retriever):
    """
    Whitespace-only queries should raise ValueError.
    """

    with pytest.raises(ValueError, match="Search query cannot be empty"):
        retriever.retrieve("   ")


def test_successful_retrieval(retriever):
    """
    Verify that relevant chunks are retrieved.
    """

    retriever.embedding_manager.generate_embedding.return_value = [0.1, 0.2, 0.3]

    expected_results = [
        {
            "content": "Abrar completed B.Tech in Computer Science.",
            "metadata": {"source": "education.md"},
        }
    ]

    retriever.vector_store.search.return_value = expected_results

    results = retriever.retrieve("Tell me about Abrar's education")

    assert results == expected_results

    retriever.embedding_manager.generate_embedding.assert_called_once_with(
        "Tell me about Abrar's education"
    )

    retriever.vector_store.search.assert_called_once_with(
        query_embedding=[0.1, 0.2, 0.3], top_k=5
    )


def test_no_results(retriever):
    """
    Verify that an empty retrieval result returns an empty list.
    """

    retriever.embedding_manager.generate_embedding.return_value = [0.1, 0.2, 0.3]

    retriever.vector_store.search.return_value = []

    results = retriever.retrieve("Unknown information")

    assert results == []


def test_get_context(retriever):
    """
    Verify that retrieved documents are combined into context.
    """

    retriever.retrieve = MagicMock(
        return_value=[
            {
                "content": "Abrar knows Python and SQL.",
                "metadata": {"source": "skills.md"},
            },
            {
                "content": "Abrar completed B.Tech in CSE.",
                "metadata": {"source": "education.md"},
            },
        ]
    )

    context = retriever.get_context("Tell me about Abrar")

    assert "Python and SQL" in context
    assert "B.Tech in CSE" in context
    assert "skills.md" in context
    assert "education.md" in context


def test_get_context_without_results(retriever):
    """
    Verify that no context is returned when retrieval finds nothing.
    """

    retriever.retrieve = MagicMock(return_value=[])

    context = retriever.get_context("Unknown information")

    assert context == ""


def test_custom_top_k():
    """
    Verify that a custom retrieval count is accepted.
    """

    with (
        patch("src.rag.retriever.EmbeddingManager"),
        patch("src.rag.retriever.VectorStore"),
    ):
        instance = Retriever(top_k=3)

        assert instance.top_k == 3
