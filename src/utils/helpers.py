import re
from datetime import datetime


def clean_text(text: str) -> str:
    """
    Clean unnecessary spaces and formatting from text.
    """

    if not isinstance(text, str):
        return ""

    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def validate_question(question: str) -> bool:
    """
    Check whether a visitor's question is valid.
    """

    return (
        isinstance(question, str)
        and bool(question.strip())
        and len(question.strip()) <= 1000
    )


def format_response(response: str | None) -> str:
    """
    Format an AI-generated response.
    """

    if not response:
        return "Sorry, I couldn't generate a response."

    return response.strip()


def get_timestamp() -> str:
    """
    Return the current timestamp in ISO format.
    """

    return datetime.now().astimezone().isoformat(timespec="seconds")


def truncate_text(text: str, max_length: int = 200) -> str:
    """
    Shorten text while preserving readability.
    """

    if not isinstance(text, str):
        return ""

    text = text.strip()

    if len(text) <= max_length:
        return text

    return text[:max_length].rstrip() + "..."


def safe_filename(filename: str) -> str:
    """
    Remove unsafe characters from a filename.
    """

    filename = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", filename)

    return filename.strip(" .") or "untitled"


if __name__ == "__main__":
    sample_text = "  Hello    Abrar AI!   \n\n\nWelcome. "

    print("Cleaned text:", clean_text(sample_text))
    print("Question valid:", validate_question("Tell me about Abrar"))
    print("Formatted response:", format_response("Hello!"))
    print("Timestamp:", get_timestamp())
    print("Short text:", truncate_text("Abrar AI Personal RAG Assistant", 15))
    print("Safe filename:", safe_filename("Abrar:Profile?.md"))
