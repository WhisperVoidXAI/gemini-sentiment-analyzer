"""Gemini Sentiment Analyzer — a Flask web app for Arabic/English sentiment analysis."""

from __future__ import annotations

import logging

from flask import Flask

from .analyzer import Analyzer, GeminiAnalyzer
from .config import Settings

__version__ = "2.0.0"


def create_app(settings: Settings | None = None, analyzer: Analyzer | None = None) -> Flask:
    """Application factory.

    ``analyzer`` can be injected (e.g. a fake in tests). When omitted, a Gemini analyzer
    is created if an API key is configured; otherwise the API answers 503.
    """
    settings = settings or Settings.from_env()
    if analyzer is None and settings.gemini_api_key:
        analyzer = GeminiAnalyzer(settings.gemini_api_key, settings.gemini_model)

    app = Flask(__name__)
    app.config["SETTINGS"] = settings
    app.extensions["analyzer"] = analyzer

    from .routes import bp

    app.register_blueprint(bp)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    return app
