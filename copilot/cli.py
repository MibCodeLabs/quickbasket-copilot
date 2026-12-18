"""Terminal commands for the support copilot (R27, L8)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any
from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage

from copilot.agent import build_agent
from copilot.config import get_model
from copilot.logs import summarize_logs
from copilot.store import Store

DEFAULT_LOG = "logs/copilot.jsonl"


def chat(log_path: str = DEFAULT_LOG) -> None:
    """Run the staff chat until `exit`; `new` starts a fresh thread."""
    model = get_model()
    store = Store()
    agent = build_agent(model, store, log_path=log_path)
    thread_id = str(uuid4())
    print("QuickBasket copilot. Type 'new' for a new chat, 'exit' to stop.")

    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not text:
            continue
        command = text.lower()
        if command == "exit":
            break
        if command == "new":
            thread_id = str(uuid4())
            print("Started a new chat.")
            continue

        reply = ""
        for chunk in agent.stream(
            {"messages": [HumanMessage(text)]},
            config={"configurable": {"thread_id": thread_id}},
            context={"thread_id": thread_id},
            stream_mode="updates",
        ):
            for node, state in chunk.items():
                messages: list[Any] = (state or {}).get("messages", [])
                if node == "tools":
                    for message in messages:
                        name = getattr(message, "name", None)
                        if name:
                            print(f"...using {name}", flush=True)
                for message in messages:
                    if isinstance(message, AIMessage) and message.text:
                        reply = message.text

        if reply:
            print(f"Copilot: {reply}")


def logs(last: int | None = None, log_path: str = DEFAULT_LOG) -> None:
    """Print the summary, or the last `last` lines in readable form."""
    path = Path(log_path)
    if last is None:
        for key, value in summarize_logs(path).items():
            print(f"{key}: {value}")
        return

    if not path.exists():
        print("(no log lines)")
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines()[-last:]:
        try:
            line = json.loads(raw_line)
        except json.JSONDecodeError:
            print("(malformed line)")
            continue
        extra = ""
        if "tool" in line:
            extra = f" tool={line['tool']} ok={line.get('ok')}"
        if "rule" in line:
            extra = f" rule={line['rule']}"
        text = str(line.get("text", ""))
        rendered = f"{line.get('time', '')} {line.get('level', '')} {line.get('event', '')}{extra} {text}"
        print(rendered[:500])


def main(argv: list[str] | None = None) -> None:
    """Parse the `chat` and `logs` commands."""
    parser = argparse.ArgumentParser(prog="copilot")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("chat")
    logs_command = commands.add_parser("logs")
    logs_command.add_argument("--last", type=int, default=None)
    args = parser.parse_args(argv)

    if args.command == "chat":
        chat()
    elif args.command == "logs":
        logs(last=args.last)


if __name__ == "__main__":
    main()
