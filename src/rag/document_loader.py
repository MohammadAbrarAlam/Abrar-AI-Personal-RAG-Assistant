from pathlib import Path
from typing import Dict, List

from src.utils.helpers import clean_text


def load_documents(
    knowledge_base_path: str | Path = "./knowledge_base",
) -> List[Dict[str, object]]:
    """Load Markdown and text files from the personal knowledge base."""

    root = Path(knowledge_base_path)
    if not root.exists():
        return []

    documents: List[Dict[str, object]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
            continue

        content = clean_text(path.read_text(encoding="utf-8"))
        if content:
            documents.append(
                {
                    "content": content,
                    "metadata": {
                        "source": path.name,
                        "file_type": path.suffix.lower(),
                    },
                }
            )

    return documents
