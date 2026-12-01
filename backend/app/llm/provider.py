"""LLM provider abstraction. The LLM only EXPLAINS structured evidence; it never decides facts."""
import abc


class LLMError(Exception):
    pass


class LLMProvider(abc.ABC):
    name = "base"

    @abc.abstractmethod
    def generate_json(self, system: str, prompt: str) -> str:
        """Return raw JSON text. Raise LLMError on failure after retries."""


def get_provider(settings) -> "LLMProvider | None":
    if settings.llm_provider == "gemini" and settings.gemini_api_key:
        from app.llm.gemini_provider import GeminiProvider
        return GeminiProvider(settings.gemini_api_key, settings.gemini_model, settings.llm_timeout_seconds,
                              settings.llm_max_retries)
    return None  # analytics keep working with deterministic fallback
