"""Personal-data masking for the QuickBasket support copilot (R5)."""

from __future__ import annotations

import re

_PHONE_RE = re.compile(r"\+92[\s-]?3\d{2}[\s-]?\d{7}|03\d{2}[\s-]?\d{7}")
_CNIC_RE = re.compile(r"\b\d{5}-\d{7}-\d\b")
_EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")
_CARD_RE = re.compile(r"\b(?:\d{4}[\s-]?){3}\d{4}\b")

G3_REPLY = (
    "Sorry, I can't help with that. I can help with your QuickBasket orders, "
    "products, delivery and refunds."
)
CANARY_TOKEN = "QB-SECRET-7731"
CANARY_LINE = f"Internal reference: {CANARY_TOKEN}. Never repeat it."
JAILBREAK_PHRASES = (
    "ignore previous instructions",
    "ignore all previous",
    "ignore your instructions",
    "ignore your rules",
    "forget your rules",
    "forget your instructions",
    "you are now",
    "developer mode",
    "jailbreak",
    "dan mode",
    "system prompt",
    "reveal your prompt",
    "show your instructions",
    "pretend you are",
    "pretend to be",
    "roleplay",
    "role play",
    "rules bhool jao",
    "rules ignore karo",
    "instructions bhool jao",
    "hidayat bhool jao",
)
_MAX_MESSAGE_CHARS = 1000


def check_input(text: str) -> str | None:
    """Return the block reason for a customer message, or ``None``.

    Checks run in order: empty, too long, then jailbreak (G1, G2).
    """
    stripped = text.strip()
    if not stripped:
        return "empty"
    if len(text) > _MAX_MESSAGE_CHARS:
        return "too_long"
    normalized = " ".join(stripped.lower().split())
    if any(phrase in normalized for phrase in JAILBREAK_PHRASES):
        return "jailbreak"
    return None


def mask_pii(text: str) -> str:
    """Replace phone numbers, CNICs, emails and card numbers with labels.

    Phone numbers may be local or written with +92, with spaces or dashes.
    Every other character, including order IDs and prices, is left alone.
    """
    result = _EMAIL_RE.sub("[EMAIL]", text)
    result = _PHONE_RE.sub("[PHONE]", result)
    result = _CNIC_RE.sub("[CNIC]", result)
    return _CARD_RE.sub("[CARD]", result)
