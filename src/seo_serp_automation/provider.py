"""Search-provider abstraction and Serper implementation."""
from abc import ABC, abstractmethod
from typing import Any
import requests

class SearchProviderError(RuntimeError):
    """Raised when a search provider cannot complete a query."""

class SearchProvider(ABC):
    @abstractmethod
    def search(self, keyword: str) -> list[dict[str, Any]]:
        """Return organic results in ranking order."""

class SerperProvider(SearchProvider):
    """Google SERP client. Serper's organic array excludes sponsored blocks."""
    def __init__(self, api_key: str, endpoint: str = "https://google.serper.dev/search", country: str = "ir", language: str = "fa", num_results: int = 10, timeout: int = 30, max_retries: int = 3, backoff_seconds: float = 2.0, session: requests.Session | None = None) -> None:
        self.endpoint, self.country, self.language = endpoint, country, language
        self.num_results, self.timeout = num_results, timeout
        self.max_retries, self.backoff_seconds = max_retries, backoff_seconds
        self.session = session or requests.Session()
        self.session.headers.update({"X-API-KEY": api_key, "Content-Type": "application/json"})

    def search(self, keyword: str) -> list[dict[str, Any]]:
        payload = {"q": keyword, "gl": self.country, "hl": self.language, "num": self.num_results}
        last_error: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                response = self.session.post(self.endpoint, json=payload, timeout=self.timeout)
                response.raise_for_status()
                data = response.json()
                if not isinstance(data, dict):
                    raise SearchProviderError("Provider returned an invalid JSON object.")
                if data.get("error"):
                    raise SearchProviderError(str(data["error"]))
                organic = data.get("organic", [])
                if not isinstance(organic, list):
                    raise SearchProviderError("Provider response has no valid organic list.")
                return organic
            except (requests.Timeout, requests.ConnectionError) as exc:
                last_error = exc
            except requests.HTTPError as exc:
                last_error = exc
                status = exc.response.status_code if exc.response is not None else None
                if status not in (429, 500, 502, 503, 504):
                    raise SearchProviderError(f"Search request failed with HTTP {status}: {exc}") from exc
            except requests.RequestException as exc:
                raise SearchProviderError(f"Search request failed: {exc}") from exc
            if attempt < self.max_retries:
                import time
                time.sleep(self.backoff_seconds * (2 ** attempt))
        raise SearchProviderError(f"Search failed after {self.max_retries + 1} attempts: {last_error}") from last_error
