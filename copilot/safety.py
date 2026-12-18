"""Personal-data masking for the QuickBasket support copilot (R5)."""

from __future__ import annotations

import re

_PHONE_RE = re.compile(r"\+92[\s-]?3\d{2}[\s-]?\d{7}|03\d{2}[\s-]?\d{7}")
_CNIC_RE = re.compile(r"\b\d{5}-\d{7}-\d\b")
_EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")
_CARD_RE = re.compile(r"\b(?:\d{4}[\s-]?){3}\d{4}\b")


def mask_pii(text: str) -> str:
    """Replace phone numbers, CNICs, emails and card numbers with labels.

    Phone numbers may be local or written with +92, with spaces or dashes.
    Every other character, including order IDs and prices, is left alone.
    """
    result = _EMAIL_RE.sub("[EMAIL]", text)
    result = _PHONE_RE.sub("[PHONE]", result)
    result = _CNIC_RE.sub("[CNIC]", result)
    return _CARD_RE.sub("[CARD]", result)
