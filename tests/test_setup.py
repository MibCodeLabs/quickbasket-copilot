"""Offline setup tests for row 0 (S7)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from langchain.agents import create_agent
from langchain.tools import tool

from copilot.config import get_model, store_today
from tests.fakes import FakeChatModel

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def test_S7_a_data_loads() -> None:
    """The given made-up data has 25 orders and 20 products."""
    orders = json.loads((DATA_DIR / "orders.json").read_text(encoding="utf-8"))
    products = json.loads((DATA_DIR / "products.json").read_text(encoding="utf-8"))

    assert len(orders) == 25
    assert len(products) == 20


def test_S7_b_fake_model_calls_one_tool() -> None:
    """The fake drives exactly one tool call inside create_agent, offline."""
    seen: list[str] = []

    @tool
    def get_order(order_id: str) -> str:
        """Look up an order by its id."""
        seen.append(order_id)
        return f"Order {order_id}"

    fake = FakeChatModel(
        script=[
            {"tool": "get_order", "args": {"order_id": "QB-1001"}},
            "Order QB-1001 found",
        ]
    )
    agent = create_agent(model=fake, tools=[get_order])
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "Where is QB-1001?"}]}
    )

    assert seen == ["QB-1001"]
    assert "QB-1001" in result["messages"][-1].content
    assert len(fake.calls) == 2


def test_S7_c_settings_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Settings are read from the environment, without a real call."""
    monkeypatch.setenv("STORE_TODAY", "2026-12-21")
    assert store_today() == "2026-12-21"

    monkeypatch.setenv("STORE_TODAY", "2026-01-01")
    assert store_today() == "2026-01-01"

    monkeypatch.setenv("GOOGLE_API_KEY", "fake-key")
    monkeypatch.setenv("MODEL", "google_genai:gemini-3.1-flash-lite")
    model = get_model()

    assert model is not None
