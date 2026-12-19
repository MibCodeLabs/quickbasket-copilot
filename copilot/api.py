"""HTTP wrapper around the support copilot (backend bonus)."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from pydantic import BaseModel

from copilot.agent import build_agent
from copilot.config import get_model
from copilot.logs import log_event, summarize_logs
from copilot.store import Store


class ChatRequest(BaseModel):
    """One customer message in one chat thread."""

    thread_id: str
    message: str


class ApproveRequest(BaseModel):
    """A staff decision on a refund waiting for approval."""

    thread_id: str
    decision: str
    reason: str = ""


def _last_reply(value: dict[str, Any]) -> str:
    """Find the final non-empty assistant text in an agent result."""
    for message in reversed(value.get("messages", [])):
        if isinstance(message, AIMessage) and message.text:
            return message.text
    return ""


def _pending_details(value: dict[str, Any], store: Store) -> dict[str, Any]:
    """Describe the refund an interrupt is waiting to run."""
    args = value.get("args", {})
    order_id = str(args.get("order_id", ""))
    sku = str(args.get("sku", ""))
    reason = str(args.get("reason", ""))
    amount = store.check_refund(order_id, sku, reason).get("amount", 0)
    return {
        "order_id": order_id,
        "sku": sku,
        "reason": reason,
        "amount": amount,
    }


def create_app(
    model: Any,
    store: Store,
    log_path: str = "logs/copilot.jsonl",
) -> FastAPI:
    """Build an API app around the given model, store and log path.

    Agents and pending decisions live on this app instance, never at module
    level, so two app instances never share chats or state.
    """
    app = FastAPI(title="QuickBasket support API")
    agents: dict[str, Any] = {}
    pending: dict[str, Any] = {}

    def _config(thread_id: str) -> dict[str, Any]:
        return {"configurable": {"thread_id": thread_id}}

    def _agent_for(thread_id: str) -> Any:
        if thread_id not in agents:
            agents[thread_id] = build_agent(
                model,
                store,
                checkpointer=InMemorySaver(),
                log_path=log_path,
            )
        return agents[thread_id]

    @app.post("/chat")
    def chat(request: ChatRequest) -> dict[str, Any]:
        """Run one turn; return a reply or the refund awaiting approval."""
        agent = _agent_for(request.thread_id)
        result = agent.invoke(
            {"messages": [HumanMessage(request.message)]},
            config=_config(request.thread_id),
            context={"thread_id": request.thread_id},
            version="v2",
        )
        interrupts = getattr(result, "interrupts", ())
        if interrupts:
            pending[request.thread_id] = interrupts
            return {"pending": _pending_details(interrupts[0].value, store)}
        return {"reply": _last_reply(result.value)}

    @app.post("/approve")
    def approve(request: ApproveRequest) -> dict[str, Any]:
        """Resume a paused chat with the staff decision and log it."""
        if request.decision not in ("approve", "reject"):
            raise HTTPException(status_code=400, detail="Decision must be approve or reject")
        interrupts = pending.pop(request.thread_id, None)
        if not interrupts or request.thread_id not in agents:
            raise HTTPException(status_code=400, detail="No pending refund for this thread")

        log_event(
            log_path,
            "approval",
            tool="issue_refund",
            decision=request.decision,
            reason=request.reason,
            thread_id=request.thread_id,
        )
        decision: dict[str, Any] = {"type": request.decision}
        if request.decision == "reject":
            decision["message"] = request.reason
        decisions = {item.id: decision for item in interrupts}
        result = agents[request.thread_id].invoke(
            Command(resume=decisions),
            config=_config(request.thread_id),
            context={"thread_id": request.thread_id},
            version="v2",
        )
        return {"reply": _last_reply(result.value), "decision": request.decision}

    @app.get("/tickets")
    def tickets() -> list[dict[str, Any]]:
        """Return the tickets created so far."""
        return store.list_tickets()

    @app.get("/refunds")
    def refunds() -> list[dict[str, Any]]:
        """Return the refunds paid so far."""
        return store.list_refunds()

    @app.get("/logs/summary")
    def logs_summary() -> dict[str, int]:
        """Return the same event counts as the terminal summary."""
        return summarize_logs(log_path)

    return app


def main() -> None:
    """Run the API locally with the model from settings."""
    import uvicorn

    uvicorn.run(create_app(get_model(), Store()), host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
