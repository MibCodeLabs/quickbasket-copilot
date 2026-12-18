"""JSONL logging and summaries for the support copilot (L1–L8)."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from copilot.safety import mask_pii

_TEXT_CAP = 500
_BLOCKED_TEXT_CAP = 200
_EVENT_LEVELS = {
    "guardrail_blocked": "WARNING",
    "prompt_leak_blocked": "WARNING",
    "chat_flagged": "WARNING",
    "error": "ERROR",
}


def _masked(value: Any) -> Any:
    """Mask personal data in every string, inside dicts and lists too."""
    if isinstance(value, str):
        return mask_pii(value)
    if isinstance(value, dict):
        return {key: _masked(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_masked(item) for item in value]
    return value


def _capped(event: str, key: str, value: Any) -> Any:
    """Cap message text at 500 characters and blocked text at 200 (L4)."""
    if key != "text" or not isinstance(value, str):
        return value
    limit = _BLOCKED_TEXT_CAP if event == "guardrail_blocked" else _TEXT_CAP
    return value[:limit]


def log_event(
    path: str | Path,
    event: str,
    level: str = "INFO",
    **fields: Any,
) -> dict[str, Any]:
    """Append one masked JSON line and return it as a dict (L1–L6)."""
    effective_level = _EVENT_LEVELS.get(event, level) if level == "INFO" else level
    line: dict[str, Any] = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "level": effective_level,
        "event": event,
    }
    for key, value in fields.items():
        line[key] = _capped(event, key, _masked(value))

    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(line, ensure_ascii=False) + "\n")
    return line


def summarize_logs(path: str | Path) -> dict[str, int]:
    """Count the events the client asked for; a missing file gives zeros (L7)."""
    counts = {
        "messages_in": 0,
        "messages_out": 0,
        "tool_calls": 0,
        "tool_errors": 0,
        "blocked": 0,
        "refunds_approved": 0,
        "refunds_rejected": 0,
        "errors": 0,
    }

    source = Path(path)
    if not source.exists():
        return counts

    for raw_line in source.read_text(encoding="utf-8").splitlines():
        try:
            line = json.loads(raw_line)
        except json.JSONDecodeError:
            counts["errors"] += 1
            continue

        event = line.get("event")
        if event == "message_in":
            counts["messages_in"] += 1
        elif event == "message_out":
            counts["messages_out"] += 1
        elif event == "tool_call":
            counts["tool_calls"] += 1
            if line.get("ok") is False:
                counts["tool_errors"] += 1
        elif event in ("guardrail_blocked", "prompt_leak_blocked"):
            counts["blocked"] += 1
        elif event == "approval":
            decision = line.get("decision")
            if decision in ("approve", "auto"):
                counts["refunds_approved"] += 1
            elif decision == "reject":
                counts["refunds_rejected"] += 1

        if line.get("level") == "ERROR":
            counts["errors"] += 1

    return counts
