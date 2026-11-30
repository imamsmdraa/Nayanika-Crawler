import os
from typing import Protocol


class AIProvider(Protocol):
    def classify(self, text: str) -> dict: ...


class NoAIProvider:
    def classify(self, text: str) -> dict:
        return {
            "category_candidates": [],
            "explanation": "AI classification is unavailable because no provider credential is configured.",
            "uncertainty": "high",
            "is_final_determination": False,
        }


def get_ai_provider() -> AIProvider:
    if not os.getenv("AI_API_KEY"):
        return NoAIProvider()
    raise RuntimeError("No AI provider implementation is configured")
