"""HTTP routes: the web page and a small JSON API."""

from __future__ import annotations

from flask import Blueprint, current_app, jsonify, render_template, request

from . import __version__
from .analyzer import AnalyzerError

bp = Blueprint("main", __name__)


def _error(message: str, status: int):
    return jsonify({"error": message}), status


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/health")
def health():
    ready = current_app.extensions.get("analyzer") is not None
    return jsonify({"status": "ok", "version": __version__, "analyzer_ready": ready})


@bp.post("/api/analyze")
def analyze():
    analyzer = current_app.extensions.get("analyzer")
    if analyzer is None:
        return _error("GEMINI_API_KEY is not configured on the server", 503)

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _error("Request body must be a JSON object", 400)

    text = payload.get("text")
    if not isinstance(text, str) or not text.strip():
        return _error("Field 'text' is required", 400)

    max_len = current_app.config["SETTINGS"].max_text_length
    if len(text) > max_len:
        return _error(f"Text is too long (max {max_len} characters)", 413)

    try:
        result = analyzer.analyze(text.strip())
    except AnalyzerError as exc:
        return _error(str(exc), 502)
    return jsonify(result.model_dump(mode="json"))
