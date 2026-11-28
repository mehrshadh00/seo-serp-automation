"""Application configuration."""
from dataclasses import dataclass
import os
from pathlib import Path
from dotenv import load_dotenv

@dataclass(frozen=True)
class Settings:
    api_key: str
    endpoint: str = "https://google.serper.dev/search"
    country: str = "ir"
    language: str = "fa"
    results_per_search: int = 10
    organic_results_per_keyword: int = 5
    timeout_seconds: int = 30
    # One retry bounds a single 1,000-keyword run to at most 2,000 attempts.
    # The advertised signup allowance has been 2,500 queries; verify current terms/quota.
    max_retries: int = 1
    retry_backoff_seconds: float = 2.0

    @classmethod
    def from_env(cls, env_file: str | Path | None = None) -> "Settings":
        load_dotenv(dotenv_path=env_file)
        api_key = os.getenv("SERPER_API_KEY", "").strip()
        if not api_key or api_key == "replace_me":
            raise ValueError("SERPER_API_KEY is missing. Copy .env.example to .env and add your Serper API key.")
        return cls(api_key=api_key)
