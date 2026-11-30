import logging
import time

import httpx

from app.llm.provider import LLMError, LLMProvider

log = logging.getLogger(__name__)
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


class GeminiProvider(LLMProvider):
    name = "gemini"

    def __init__(self, api_key: str, model: str, timeout: float, max_retries: int):
        self.api_key, self.model, self.timeout, self.max_retries = api_key, model, timeout, max_retries

    def generate_json(self, system: str, prompt: str) -> str:
        body = {"systemInstruction": {"parts": [{"text": system}]},
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"}}
        last = None
        for attempt in range(self.max_retries):
            try:
                r = httpx.post(URL.format(model=self.model), json=body, timeout=self.timeout,
                               headers={"x-goog-api-key": self.api_key})
                if r.status_code == 429 or r.status_code >= 500:  # rate limit / transient
                    wait = float(r.headers.get("retry-after", 2 ** attempt))
                    last = f"HTTP {r.status_code}"
                    log.warning("Gemini %s, retrying in %.1fs", last, wait)
                    time.sleep(min(wait, 10))
                    continue
                r.raise_for_status()
                return r.json()["candidates"][0]["content"]["parts"][0]["text"]
            except (httpx.TimeoutException, httpx.TransportError) as exc:
                last = str(exc)
                time.sleep(2 ** attempt)
            except (KeyError, IndexError, ValueError, httpx.HTTPStatusError) as exc:
                raise LLMError(f"Bad Gemini response: {exc}") from exc
        raise LLMError(f"Gemini failed after {self.max_retries} attempts: {last}")
