"""Offline tests for Feature 2: the support agent and memory (R24–R29)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from langchain_core.messages import HumanMessage

from copilot.agent import TOOL_NAMES, build_agent
from copilot.store import Store
from tests.fakes import FakeChatModel

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
TODAY = "2026-12-21"


def _store() -> Store:
    """A store using the given data and fixed store date."""
    return Store(data_dir=str(DATA_DIR), today=TODAY)


def _invoke(agent: Any, text: str, thread_id: str) -> dict[str, Any]:
    """Run one chat turn with an explicit thread id."""
    return agent.invoke(
        {"messages": [HumanMessage(text)]},
        config={"configurable": {"thread_id": thread_id}},
        context={"thread_id": thread_id},
    )


def test_R24_a_exact_tool_names() -> None:
    """The agent advertises exactly the five client tools."""
    assert TOOL_NAMES == [
        "get_order",
        "find_products",
        "check_refund",
        "issue_refund",
        "create_ticket",
    ]


def test_R24_b_get_order_tool_uses_the_store(tmp_path: Path) -> None:
    """A scripted tool call reaches get_order and returns real order text."""
    fake = FakeChatModel(
        script=[
            {"tool": "get_order", "args": {"order_id": "qb1005"}},
            "Order qb1005 is out for delivery.",
        ]
    )
    agent = build_agent(fake, _store(), log_path=str(tmp_path / "a.jsonl"))
    result = _invoke(agent, "Where is my order qb1005?", "t-order")
    tool_message = next(
        message for message in result["messages"] if getattr(message, "name", "") == "get_order"
    )
    assert "QB-1005" in tool_message.content
    assert "out_for_delivery" in tool_message.content


def test_R24_c_find_products_tool(tmp_path: Path) -> None:
    """The product tool returns a real product from the given data."""
    fake = FakeChatModel(
        script=[
            {"tool": "find_products", "args": {"query": "milk"}},
            "We have Fresh milk.",
        ]
    )
    agent = build_agent(fake, _store(), log_path=str(tmp_path / "b.jsonl"))
    result = _invoke(agent, "Do you sell milk?", "t-product")
    tool_message = next(
        message for message in result["messages"] if getattr(message, "name", "") == "find_products"
    )
    assert "F-102" in tool_message.content


def test_R24_d_check_refund_tool(tmp_path: Path) -> None:
    """The refund-check tool returns eligibility and amount from the store."""
    fake = FakeChatModel(
        script=[
            {
                "tool": "check_refund",
                "args": {"order_id": "QB-1001", "sku": "F-102", "reason": "damaged"},
            },
            "That item can be refunded.",
        ]
    )
    agent = build_agent(fake, _store(), log_path=str(tmp_path / "c.jsonl"))
    result = _invoke(agent, "Can I refund the milk?", "t-refund")
    tool_message = next(
        message for message in result["messages"] if getattr(message, "name", "") == "check_refund"
    )
    assert "520" in tool_message.content


def test_R24_e_create_ticket_tool(tmp_path: Path) -> None:
    """The ticket tool creates a numbered ticket in the given store."""
    fake = FakeChatModel(
        script=[
            {
                "tool": "create_ticket",
                "args": {
                    "summary": "Rider was rude",
                    "category": "complaint",
                    "priority": "high",
                },
            },
            "I have raised a ticket.",
        ]
    )
    store = _store()
    agent = build_agent(fake, store, log_path=str(tmp_path / "d.jsonl"))
    result = _invoke(agent, "The rider was rude", "t-ticket")
    tool_message = next(
        message for message in result["messages"] if getattr(message, "name", "") == "create_ticket"
    )
    assert "T-0001" in tool_message.content
    assert store.list_tickets()[0]["summary"] == "Rider was rude"


def test_R25_policies_and_behaviour_in_prompt() -> None:
    """The system prompt carries the store policies and the R25 behaviour."""
    from copilot.agent import _system_prompt

    prompt = _system_prompt()
    assert "Delivery fee is Rs 150" in prompt
    assert "use tools" in prompt.lower()
    assert "never invent" in prompt.lower()
    assert "Roman Urdu" in prompt


def test_R26_memory_is_per_thread(tmp_path: Path) -> None:
    """Two turns in one thread share the earlier messages."""
    fake = FakeChatModel(script=["First answer", "Second answer"])
    agent = build_agent(fake, _store(), log_path=str(tmp_path / "e.jsonl"))
    _invoke(agent, "Where is qb1005?", "t-memory")
    _invoke(agent, "And what was in it?", "t-memory")
    assert len(fake.calls) == 2
    assert any("Where is qb1005?" in str(message.content) for message in fake.calls[1])


def test_R26_new_thread_forgets(tmp_path: Path) -> None:
    """A different thread starts with no memory of the first chat."""
    fake = FakeChatModel(script=["First answer", "Second answer"])
    agent = build_agent(fake, _store(), log_path=str(tmp_path / "f.jsonl"))
    _invoke(agent, "My order was qb1005", "t-one")
    _invoke(agent, "What was my order number?", "t-two")
    second = fake.calls[1]
    assert not any("qb1005" in str(message.content) for message in second)


def test_R27_tool_steps_show_before_final_reply(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The CLI shows a tool step while working, then the final reply."""
    from copilot import cli

    fake = FakeChatModel(
        script=[
            {"tool": "get_order", "args": {"order_id": "qb1005"}},
            "Order QB-1005 is out for delivery.",
        ]
    )
    monkeypatch.setattr(cli, "get_model", lambda: fake)
    answers = iter(["Where is my order qb1005?", "exit"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))

    cli.chat(log_path=str(tmp_path / "r27.jsonl"))
    output = capsys.readouterr().out
    assert "...using get_order" in output
    assert output.index("...using get_order") < output.index("Order QB-1005")


def test_R28_broken_tool_does_not_crash(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A tool that raises produces an apology and the chat keeps running."""
    store = _store()

    def broken_get_order(order_id: str) -> None:
        raise RuntimeError("tool unavailable")

    monkeypatch.setattr(store, "get_order", broken_get_order)
    fake = FakeChatModel(
        script=[
            {"tool": "get_order", "args": {"order_id": "QB-1005"}},
            "Sorry, I could not check that. I can make a ticket.",
        ]
    )
    agent = build_agent(fake, store, log_path=str(tmp_path / "g.jsonl"))
    result = _invoke(agent, "Check the order", "t-error")
    assert "Sorry" in result["messages"][-1].content
    lines = [json.loads(line) for line in (tmp_path / "g.jsonl").read_text().splitlines()]
    assert any(line["event"] == "tool_call" and line["ok"] is False for line in lines)


def test_R29_model_is_not_created_in_agent_code(tmp_path: Path) -> None:
    """The agent uses the model it is given and never builds one itself."""
    from pathlib import Path as P

    source = (P(__file__).resolve().parents[1] / "copilot" / "agent.py").read_text()
    assert "init_chat_model" not in source
    assert "get_model" not in source
