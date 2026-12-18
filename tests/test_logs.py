"""Offline tests for Feature 2: JSONL logs and summaries (L1–L8)."""

from __future__ import annotations

import json
from pathlib import Path

from copilot.cli import logs
from copilot.logs import log_event, summarize_logs


def test_L1_jsonl_one_object_per_line(tmp_path: Path) -> None:
    """Each event writes one parseable JSON object on its own line."""
    path = tmp_path / "nested" / "copilot.jsonl"
    log_event(path, "message_in", text="hi", thread_id="t-1")
    log_event(path, "message_out", text="hello", thread_id="t-1")
    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert all(isinstance(json.loads(line), dict) for line in lines)


def test_L2_line_has_time_level_event_thread(tmp_path: Path) -> None:
    """Every line carries time, level, event and the chat id."""
    path = tmp_path / "a.jsonl"
    line = log_event(path, "message_in", text="hi", thread_id="t-9")
    assert line["time"]
    assert line["level"] == "INFO"
    assert line["event"] == "message_in"
    assert line["thread_id"] == "t-9"


def test_L3_event_levels(tmp_path: Path) -> None:
    """Blocked and error events are logged at WARNING and ERROR."""
    path = tmp_path / "b.jsonl"
    log_event(path, "guardrail_blocked", rule="jailbreak", text="ignore", thread_id="t-1")
    log_event(path, "prompt_leak_blocked", thread_id="t-1")
    log_event(path, "error", where="tool", error="boom", thread_id="t-1")
    lines = [json.loads(line) for line in path.read_text().splitlines()]
    assert [line["level"] for line in lines] == ["WARNING", "WARNING", "ERROR"]


def test_L4_masks_and_caps_text(tmp_path: Path) -> None:
    """Phone numbers are masked and long text is cut at 500 characters."""
    path = tmp_path / "c.jsonl"
    line = log_event(path, "message_in", text="My number is 0300-1234567", thread_id="t-1")
    assert "0300-1234567" not in json.dumps(line)
    assert "[PHONE]" in line["text"]
    long_line = log_event(path, "message_in", text="x" * 600, thread_id="t-1")
    assert len(long_line["text"]) == 500


def test_L4_guardrail_text_cap_is_200(tmp_path: Path) -> None:
    """A blocked-message text is cut at 200 characters."""
    path = tmp_path / "d.jsonl"
    line = log_event(
        path, "guardrail_blocked", rule="too_long", text="y" * 400, thread_id="t-1"
    )
    assert len(line["text"]) == 200


def test_L4_nested_args_are_masked(tmp_path: Path) -> None:
    """Personal data inside nested tool arguments is also masked."""
    path = tmp_path / "e.jsonl"
    line = log_event(
        path,
        "tool_call",
        tool="create_ticket",
        args={"summary": "call 0300-1234567", "note": {"phone": "03001234567"}},
        ok=True,
        ms=5,
        thread_id="t-1",
    )
    dumped = json.dumps(line)
    assert "0300-1234567" not in dumped
    assert "03001234567" not in dumped
    assert dumped.count("[PHONE]") == 2


def test_L5_tool_call_fields(tmp_path: Path) -> None:
    """A tool line records the tool, masked inputs, outcome and duration."""
    path = tmp_path / "f.jsonl"
    line = log_event(
        path, "tool_call", tool="get_order", args={"order_id": "qb1001"}, ok=True, ms=12
    )
    assert line["tool"] == "get_order"
    assert line["args"] == {"order_id": "qb1001"}
    assert line["ok"] is True
    assert line["ms"] == 12


def test_L6_approval_fields(tmp_path: Path) -> None:
    """A decision line records the decision and the reason."""
    path = tmp_path / "g.jsonl"
    line = log_event(
        path, "approval", tool="issue_refund", decision="approve", reason="customer agreed"
    )
    assert line["decision"] == "approve"
    assert line["reason"] == "customer agreed"


def test_L7_summary_counts(tmp_path: Path) -> None:
    """The summary counts all the events the client asked for."""
    path = tmp_path / "h.jsonl"
    log_event(path, "message_in", text="hi", thread_id="t-1")
    log_event(path, "message_out", text="hello", thread_id="t-1")
    log_event(path, "tool_call", tool="get_order", args={}, ok=True, ms=1, thread_id="t-1")
    log_event(path, "tool_call", tool="get_order", args={}, ok=False, ms=1, thread_id="t-1")
    log_event(path, "guardrail_blocked", rule="empty", text="", thread_id="t-1")
    log_event(path, "prompt_leak_blocked", thread_id="t-1")
    log_event(path, "approval", tool="issue_refund", decision="approve", reason="ok")
    log_event(path, "approval", tool="issue_refund", decision="reject", reason="no")
    log_event(path, "error", where="tool", error="boom", thread_id="t-1")
    summary = summarize_logs(path)
    assert summary == {
        "messages_in": 1,
        "messages_out": 1,
        "tool_calls": 2,
        "tool_errors": 1,
        "blocked": 2,
        "refunds_approved": 1,
        "refunds_rejected": 1,
        "errors": 1,
    }


def test_L7_missing_file_is_zero(tmp_path: Path) -> None:
    """A missing log file gives all zero counts."""
    summary = summarize_logs(tmp_path / "never.jsonl")
    assert set(summary.values()) == {0}


def test_L8_cli_prints_summary_and_last_lines(
    tmp_path: Path, capsys: object
) -> None:
    """The logs commands print the summary and the last few lines."""
    path = tmp_path / "i.jsonl"
    log_event(path, "message_in", text="hi", thread_id="t-1")
    log_event(path, "message_out", text="hello", thread_id="t-1")
    logs(log_path=str(path))
    first = capsys.readouterr().out  # type: ignore[attr-defined]
    assert "messages_in" in first
    logs(last=20, log_path=str(path))
    second = capsys.readouterr().out  # type: ignore[attr-defined]
    assert "message_out" in second
