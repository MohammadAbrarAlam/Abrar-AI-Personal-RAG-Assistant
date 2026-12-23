"""
Abrar AI - Personal RAG Assistant
Main Flask Application
"""

import logging
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask.json.provider import DefaultJSONProvider
from flask_cors import CORS


class UnsortedJSONProvider(DefaultJSONProvider):
    sort_keys = False

# Load environment variables
load_dotenv()

# Flask application
app = Flask(__name__)
CORS(app)
app.json = UnsortedJSONProvider(app)

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# RAG pipeline initialization
rag_pipeline = None

try:
    from src.rag.rag_pipeline import RAGPipeline

    rag_pipeline = RAGPipeline()

    logger.info("RAG pipeline initialized successfully.")

except Exception:
    logger.exception("RAG pipeline initialization failed.")


# --------------------------------------------------
# HOME ROUTE
# --------------------------------------------------

@app.route("/", methods=["GET"])
def home():
    """Display chatbot homepage."""
    return render_template("index.html")


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.route("/api/health", methods=["GET"])
def health():
    """Check Flask and RAG pipeline status."""

    return jsonify({
        "status": "success",
        "application": "Abrar AI Personal RAG Assistant",
        "flask": "running",
        "rag_pipeline": (
            "ready" if rag_pipeline is not None
            else "not initialized"
        )
    }), 200


# --------------------------------------------------
# CHAT API
# --------------------------------------------------

@app.route("/api/chat", methods=["POST"])
def chat():
    """Receive a question and generate a RAG response."""

    try:
        # Check RAG pipeline
        if rag_pipeline is None:
            return jsonify({
                "status": "error",
                "message": "RAG pipeline is not initialized."
            }), 503

        # Validate JSON request
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "status": "error",
                "message": "Invalid JSON request."
            }), 400

        # Support both question and message keys
        question = data.get("question") or data.get("message") or ""

        if not isinstance(question, str):
            return jsonify({
                "status": "error",
                "message": "Question must be a string."
            }), 400

        question = question.strip()

        if not question:
            return jsonify({
                "status": "error",
                "message": "Question cannot be empty."
            }), 400

        logger.info("Received chat question.")

        # Generate RAG response
        result = rag_pipeline.query(question)

        # Process response
        if isinstance(result, dict):
            answer = (
                result.get("answer")
                or result.get("response")
                or result.get("result")
                or ""
            )

            sources = result.get("sources", [])

        else:
            answer = result
            sources = []

        # Validate answer
        if not isinstance(answer, str):
            answer = str(answer) if answer is not None else ""

        answer = answer.strip()

        if not answer:
            answer = (
                "I couldn't find enough verified information "
                "to answer your question."
            )

        # Normalize sources
        if sources is None:
            sources = []
        elif not isinstance(sources, list):
            sources = [sources]

        # Return JSON response
        return jsonify({
            "status": "success",
            "success": True,
            "question": question,

            # Both keys support different frontend implementations
            "answer": answer,
            "response": answer,

            "sources": sources
        }), 200

    except Exception:
        logger.exception("Error while processing chat request.")

        return jsonify({
            "status": "error",
            "success": False,
            "message": (
                "Something went wrong while processing "
                "your question."
            )
        }), 500


# --------------------------------------------------
# ERROR HANDLERS
# --------------------------------------------------

@app.errorhandler(404)
def page_not_found(error):
    return jsonify({
        "status": "error",
        "message": "The requested endpoint was not found."
    }), 404


@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({
        "status": "error",
        "message": "An internal server error occurred."
    }), 500


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    debug_mode = (
        os.getenv("FLASK_DEBUG", "False").lower() == "true"
    )

    port = int(os.getenv("PORT", "5000"))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=debug_mode
    )
