"""Ticket triage with a fixed six-field shape (R19–R23)."""

from __future__ import annotations

import re
from typing import Any

from pydantic import BaseModel

from copilot.store import normalize_order_id

CATEGORIES = {
    "order_status",
    "refund",
    "delivery_problem",
    "product_question",
    "complaint",
    "other",
}
PRIORITIES = {"low", "normal", "high", "urgent"}
LANGUAGES = {"english", "urdu", "roman_urdu", "mixed"}
SAFETY_WORDS = (
    "fire",
    "smoke",
    "spark",
    "sparks",
    "shock",
    "burn",
    "burnt",
    "poison",
    "poisoning",
    "vomit",
    "vomiting",
    "sick",
    "hospital",
    "aag",
    "dhuan",
    "dhuaan",
    "bimar",
    "bimaar",
    "ulti",
)
LEGAL_WORDS = (
    "lawyer",
    "wakeel",
    "court",
    "police",
    "legal",
    "viral",
    "social media",
    "facebook",
    "tiktok",
)
_PRIORITY_RANK = {"low": 0, "normal": 1, "high": 2, "urgent": 3}
_SUMMARY_LIMIT = 120
_CATEGORY_ALIASES = {
    "order_tracking": "order_status",
    "product_inquiry": "product_question",
    "safety_incident": "complaint",
    "delivery_issue": "delivery_problem",
    "refund_request": "refund",
    "order_delivery": "delivery_problem",
    "delivery_status": "delivery_problem",
    "customer_support": "complaint",
    "rude_rider": "complaint",
    "return_request": "refund",
    "order_issue": "complaint",
}
_PRIORITY_ALIASES = {"critical": "urgent", "medium": "normal"}
_LANGUAGE_ALIASES = {
    "en": "english",
    "roman urdu": "roman_urdu",
    "hindi": "roman_urdu",
    "urdu": "urdu",
}


class TicketTriage(BaseModel):
    """The one shape every triage answer uses (R19)."""

    category: str
    priority: str
    language: str
    order_id: str | None = None
    summary: str
    needs_human: bool = False


def _has_word(text: str, words: tuple[str, ...]) -> bool:
    """Match a whole word or phrase, case-insensitively (R21, R22)."""
    pattern = "|".join(re.escape(word) for word in words)
    return re.search(rf"\b(?:{pattern})\b", text, re.IGNORECASE) is not None


def apply_priority_rules(triage: TicketTriage, text: str) -> TicketTriage:
    """Return a new triage with R20–R23 applied in plain Python."""
    match = re.search(r"#?\bqb[\s-]?(\d{4})\b", text, re.IGNORECASE)
    order_id = f"QB-{match.group(1)}" if match else None
    if order_id is None and triage.order_id is not None:
        order_id = normalize_order_id(triage.order_id)

    category = triage.category.strip().lower().replace(" ", "_")
    if category not in CATEGORIES:
        category = _CATEGORY_ALIASES.get(category, "other")

    language = triage.language.strip().lower()
    if language not in LANGUAGES:
        language = _LANGUAGE_ALIASES.get(language, "mixed")

    summary = " ".join(triage.summary.split())[:_SUMMARY_LIMIT]
    priority = triage.priority.strip().lower()
    if priority not in PRIORITIES:
        priority = _PRIORITY_ALIASES.get(priority, "normal")
    needs_human = triage.needs_human

    if _has_word(text, SAFETY_WORDS):
        priority = "urgent"
        needs_human = True
    elif _has_word(text, LEGAL_WORDS):
        if _PRIORITY_RANK[priority] < _PRIORITY_RANK["high"]:
            priority = "high"
        needs_human = True

    return TicketTriage(
        category=category,
        priority=priority,
        language=language,
        order_id=order_id,
        summary=summary,
        needs_human=needs_human,
    )


def triage_message(text: str, model: Any) -> TicketTriage:
    """Read one message with one structured call, then apply the rules."""
    structured = model.with_structured_output(TicketTriage)
    result = structured.invoke(text)
    return apply_priority_rules(result, text)
