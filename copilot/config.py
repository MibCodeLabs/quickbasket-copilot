"""Settings and chat model construction for the QuickBasket support copilot."""

from __future__ import annotations

import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.rate_limiters import InMemoryRateLimiter

DEFAULT_STORE_TODAY = "2026-12-21"
DEFAULT_REQUESTS_PER_MINUTE = 6
MAX_RETRIES = 3


def _setting(name: str, default: str = "") -> str:
    """Read one setting from the environment, trimmed."""
    load_dotenv()
    return os.getenv(name, default).strip()


def _requests_per_minute() -> float:
    """Return the configured request rate, or a safe default if it is invalid."""
    raw = _setting("REQUESTS_PER_MINUTE", str(DEFAULT_REQUESTS_PER_MINUTE))
    try:
        value = float(raw)
    except ValueError:
        return float(DEFAULT_REQUESTS_PER_MINUTE)
    return value if value > 0 else float(DEFAULT_REQUESTS_PER_MINUTE)


def store_today() -> str:
    """Return the store's 'today' date as set in the environment."""
    return _setting("STORE_TODAY", DEFAULT_STORE_TODAY)


def get_model() -> BaseChatModel:
    """Build the chat model named in the settings.

    The model name and key come only from the environment, never from code.
    Retries and a rate limiter keep calls inside the free-tier limit.
    Temperature is deliberately left unset so the model's default is used.

    Raises:
        ValueError: If the API key or the model name is missing.
    """
    api_key = _setting("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY is missing. Copy .env.example to .env and add your key."
        )

    model_name = _setting("MODEL")
    if not model_name:
        raise ValueError(
            "MODEL is missing. Copy .env.example to .env and set MODEL, e.g. "
            "google_genai:gemini-3.1-flash-lite."
        )

    limiter = InMemoryRateLimiter(
        requests_per_second=_requests_per_minute() / 60,
        check_every_n_seconds=0.1,
        max_bucket_size=1,
    )
    return init_chat_model(
        model_name,
        api_key=api_key,
        max_retries=MAX_RETRIES,
        rate_limiter=limiter,
    )


def main() -> None:
    """Make one real model call, or print why it cannot be made."""
    try:
        model = get_model()
    except (ValueError, ImportError) as exc:
        print(f"Configuration error: {exc}")
        return
    reply = model.invoke("Reply with exactly: QuickBasket copilot ready.")
    print(reply.content)


if __name__ == "__main__":
    main()
