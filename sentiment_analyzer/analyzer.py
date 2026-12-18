"""Sentiment analysis backed by Google Gemini structured output."""

from __future__ import annotations

import logging
from enum import Enum
from typing import Protocol

from pydantic import BaseModel, Field, ValidationError

logger = logging.getLogger(__name__)


class Sentiment(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class SentimentResult(BaseModel):
    sentiment: Sentiment
    confidence: float = Field(ge=0.0, le=1.0, description="Model confidence from 0 to 1")
    explanation: str = Field(default="", description="One short sentence explaining the label")


class AnalyzerError(RuntimeError):
    """Raised when the language model cannot produce a valid result."""


class Analyzer(Protocol):
    def analyze(self, text: str) -> SentimentResult: ...


PROMPT_TEMPLATE = """You are a precise sentiment classifier for Arabic and English text.
Classify the overall sentiment of the text as exactly one of: positive, negative, neutral.
Give a confidence between 0 and 1, and a one-sentence explanation written in the
same language as the text.

Text:
\"\"\"
{text}
\"\"\"
"""


def parse_result(raw: str | None) -> SentimentResult:
    """Validate the raw JSON returned by the model."""
    if not raw:
        raise AnalyzerError("Empty response from the model")
    try:
        return SentimentResult.model_validate_json(raw)
    except ValidationError as exc:
        logger.warning("Invalid model response: %s", raw)
        raise AnalyzerError("Unexpected response format from the model") from exc


class GeminiAnalyzer:
    """Analyzer that asks Gemini for JSON matching :class:`SentimentResult`."""

    def __init__(self, api_key: str, model: str) -> None:
        from google import genai

        self._client = genai.Client(api_key=api_key)
        self._model = model

    def analyze(self, text: str) -> SentimentResult:
        from google.genai import types

        try:
            response = self._client.models.generate_content(
                model=self._model,
                contents=PROMPT_TEMPLATE.format(text=text),
                config=types.GenerateContentConfig(
                    temperature=0.0,
                    response_mime_type="application/json",
                    response_schema=SentimentResult,
                ),
            )
        except Exception as exc:  # network, quota, auth ...
            logger.exception("Gemini request failed")
            raise AnalyzerError("The AI service is unavailable, please try again") from exc
        return parse_result(response.text)
