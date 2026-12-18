"""Application settings loaded from environment variables (and an optional .env file)."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str | None
    gemini_model: str = "gemini-2.5-flash"
    max_text_length: int = 5000

    @classmethod
    def from_env(cls) -> Settings:
        load_dotenv()
        return cls(
            gemini_api_key=os.getenv("GEMINI_API_KEY") or None,
            gemini_model=os.getenv("GEMINI_MODEL", cls.gemini_model),
            max_text_length=int(os.getenv("MAX_TEXT_LENGTH", cls.max_text_length)),
        )
