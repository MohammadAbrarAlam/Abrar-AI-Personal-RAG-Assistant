from unittest.mock import MagicMock, patch

import pytest

from src.rag.rag_pipeline import RAGPipeline


@pytest.fixture
def pipeline():
    """
    Create a RAG pipeline without making real API calls.
    """

    rag = RAGPipeline.__new__(RAGPipeline)

    rag.client = MagicMock()
    rag.embedding_manager = MagicMock()
    rag.vector_store = MagicMock()
    rag.generation_model = "gemini-2.5-flash"

    return rag


def test_generation_client_has_bounded_request_timeout():
    with (
        patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}),
        patch("src.rag.rag_pipeline.genai.Client") as mock_client,
        patch("src.rag.rag_pipeline.EmbeddingManager"),
        patch("src.rag.rag_pipeline.VectorStore"),
    ):
        RAGPipeline()

    http_options = mock_client.call_args.kwargs["http_options"]
    assert http_options.timeout == 90_000
    assert http_options.retry_options.attempts == 1


def test_empty_question(pipeline):
    """
    An empty question should return a validation message.
    """

    result = pipeline.ask("")

    assert result == "Please enter a question."


def test_whitespace_question(pipeline):
    """
    A whitespace-only question should be rejected.
    """

    result = pipeline.ask("   ")

    assert result == "Please enter a question."


def test_no_relevant_results(pipeline):
    """
    Return a helpful response when no knowledge is retrieved.
    """

    pipeline.embedding_manager.generate_embedding.return_value = [0.1, 0.2]
    pipeline.vector_store.search.return_value = []

    result = pipeline.ask("Tell me about Abrar")

    assert "couldn't find relevant information" in result.lower()

    pipeline.client.models.generate_content.assert_not_called()


def test_answer_generated_from_context(pipeline):
    """
    Verify that the LLM receives retrieved personal knowledge.
    """

    pipeline.embedding_manager.generate_embedding.return_value = [0.1, 0.2]

    pipeline.vector_store.search.return_value = [
        {
            "content": "Abrar completed B.Tech in Computer Science.",
            "metadata": {"source": "education.md"},
        }
    ]

    mock_response = MagicMock()
    mock_response.text = "Abrar completed his B.Tech in Computer Science."

    pipeline.client.models.generate_content.return_value = mock_response

    result = pipeline.ask("What is Abrar's education?")

    assert "Computer Science" in result

    pipeline.client.models.generate_content.assert_called_once()


def test_query_reuses_retrieved_results(pipeline):
    pipeline.embedding_manager.generate_embedding.return_value = [0.1, 0.2]
    pipeline.vector_store.search.return_value = [
        {
            "content": "Abrar knows Python and SQL.",
            "metadata": {"source": "skills.md"},
        }
    ]

    mock_response = MagicMock()
    mock_response.text = "Abrar knows Python and SQL."
    pipeline.client.models.generate_content.return_value = mock_response

    result = pipeline.query("What skills does Abrar know?")

    assert result == {
        "answer": "Abrar knows Python and SQL.",
        "sources": ["skills.md"],
    }
    pipeline.embedding_manager.generate_embedding.assert_called_once_with(
        "What skills does Abrar know?"
    )
    pipeline.vector_store.search.assert_called_once_with(
        query_embedding=[0.1, 0.2], top_k=5
    )
    pipeline.client.models.generate_content.assert_called_once()


def test_empty_model_response(pipeline):
    """
    Handle an empty response from Gemini.
    """

    pipeline.embedding_manager.generate_embedding.return_value = [0.1, 0.2]

    pipeline.vector_store.search.return_value = [
        {"content": "Abrar knows Python and SQL.", "metadata": {"source": "skills.md"}}
    ]

    mock_response = MagicMock()
    mock_response.text = None

    pipeline.client.models.generate_content.return_value = mock_response

    result = pipeline.ask("What skills does Abrar have?")

    assert result == "I couldn't generate an answer. Please try again."
