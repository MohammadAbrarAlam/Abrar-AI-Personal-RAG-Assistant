"""
Abrar AI - Personal RAG Assistant
Main Flask Application
"""

import logging
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

# Load environment variables
load_dotenv()

# Flask application
app = Flask(__name__)
CORS(app)

app.config["JSON_SORT_KEYS"] = False

# Logging configuration
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# RAG pipeline connection
try:
    from src.rag.rag_pipeline import RAGPipeline

    rag_pipeline = RAGPipeline()
    logger.info("RAG pipeline imported successfully.")

except (ImportError, AttributeError, TypeError) as error:
    rag_pipeline = None
    logger.warning("RAG pipeline is not ready yet: %s", error)


@app.route("/", methods=["GET"])
def home():
    """Display the chatbot homepage."""
    return render_template("index.html")


@app.route("/api/health", methods=["GET"])
def health():
    """Check application and RAG pipeline status."""
    return jsonify(
        {
            "status": "success",
            "application": "Abrar AI Personal RAG Assistant",
            "flask": "running",
            "rag_pipeline": (
                "ready" if rag_pipeline is not None else "not initialized"
            ),
        }
    ), 200


@app.route("/api/chat", methods=["POST"])
def chat():
    """Receive a visitor question and return a RAG-generated answer."""

    if rag_pipeline is None:
        return jsonify(
            {"status": "error", "message": "The RAG pipeline is not ready yet."}
        ), 503

    data = request.get_json(silent=True)

    if not data:
        return jsonify(
            {"status": "error", "message": "Please send a valid JSON request."}
        ), 400

    question = data.get("question", data.get("message", "")).strip()

    if not question:
        return jsonify({"status": "error", "message": "Question cannot be empty."}), 400

    try:
        # Generate an answer using the RAG pipeline
        result = rag_pipeline.query(question)

        # Support both dictionary and string responses
        if isinstance(result, dict):
            answer = result.get("answer", "")
            sources = result.get("sources", [])
        else:
            answer = str(result)
            sources = []

        if not answer:
            answer = (
                "I couldn't find enough verified information to answer that question."
            )

        return jsonify(
            {
                "status": "success",
                "question": question,
                "answer": answer,
                "sources": sources,
            }
        ), 200

    except Exception:
        logger.exception("Error while processing chat request.")

        return jsonify(
            {
                "status": "error",
                "message": "Something went wrong while processing your question.",
            }
        ), 500


@app.errorhandler(404)
def page_not_found(error):
    del error
    return jsonify(
        {"status": "error", "message": "The requested endpoint was not found."}
    ), 404


@app.errorhandler(500)
def internal_server_error(error):
    del error
    return jsonify(
        {"status": "error", "message": "An internal server error occurred."}
    ), 500


if __name__ == "__main__":
    debug_mode = os.getenv("FLASK_DEBUG", "False").lower() == "true"

    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=debug_mode)
