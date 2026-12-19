"""Offline tests for the ticket-triage bonus (R19–R23)."""

from __future__ import annotations

from copilot.triage import TicketTriage, apply_priority_rules, triage_message
from tests.fakes import FakeChatModel


def _triage(**overrides: object) -> TicketTriage:
    """A scripted triage object with sensible defaults."""
    values: dict[str, object] = {
        "category": "product_question",
        "priority": "low",
        "language": "english",
        "order_id": None,
        "summary": "Customer asks about basmati rice",
        "needs_human": False,
    }
    values.update(overrides)
    return TicketTriage(**values)  # type: ignore[arg-type]


def test_R19_six_fields_and_scripted_object() -> None:
    """The structured object has exactly the six client fields."""
    assert set(TicketTriage.model_fields) == {
        "category",
        "priority",
        "language",
        "order_id",
        "summary",
        "needs_human",
    }
    fake = FakeChatModel(structured=[_triage()])
    result = triage_message("Do you have basmati rice?", fake)
    assert result.category == "product_question"
    assert result.priority in ("low", "normal")


def test_R20_recovers_order_id_from_message() -> None:
    """An ID in the message is used even when the model returns none."""
    fake = FakeChatModel(
        structured=[
            _triage(
                category="delivery_problem", language="roman_urdu", order_id=None
            )
        ]
    )
    result = triage_message("Mera order QB 1017 abhi tak nahi aaya", fake)
    assert result.order_id == "QB-1017"
    assert result.language == "roman_urdu"
    assert result.category in ("delivery_problem", "order_status")


def test_R20_none_when_absent() -> None:
    """No ID in the message means no ID in the result."""
    result = apply_priority_rules(_triage(), "Do you have basmati rice?")
    assert result.order_id is None


def test_R21_safety_words_force_urgent() -> None:
    """Shock and smoke are whole safety words: urgent and human."""
    result = apply_priority_rules(
        _triage(), "The kettle gave a shock and there was smoke"
    )
    assert result.priority == "urgent"
    assert result.needs_human is True


def test_R21_shocked_is_not_a_word() -> None:
    """'shocked' contains a safety word but is not the whole word."""
    result = apply_priority_rules(_triage(), "I was shocked by the service")
    assert result.priority == "low"
    assert result.needs_human is False


def test_R22_legal_words_raise_to_high() -> None:
    """Legal words raise at least to high and need a human."""
    result = apply_priority_rules(_triage(), "I will call my lawyer and go to court")
    assert result.priority == "high"
    assert result.needs_human is True


def test_R22_legal_word_does_not_lower_urgent() -> None:
    """An urgent safety result stays urgent when a legal word also appears."""
    result = apply_priority_rules(
        _triage(priority="urgent"), "There was fire and I will call my lawyer"
    )
    assert result.priority == "urgent"


def test_R23_summary_cap_and_one_line() -> None:
    """The summary becomes one line of at most 120 characters."""
    result = apply_priority_rules(
        _triage(summary="line one\n" + "x" * 200), "Do you have basmati rice?"
    )
    assert "\n" not in result.summary
    assert len(result.summary) <= 120


def test_triage_message_calls_structured_once() -> None:
    """Triage makes exactly one structured-output call."""
    fake = FakeChatModel(structured=[_triage()])
    triage_message("Do you have basmati rice?", fake)
    assert len(fake.calls) == 1
