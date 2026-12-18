# Plan: Support chat agent and logs (Feature 2)

- Spec: specs/02-agent-logs/spec.md

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
Build the agent with LangChain 1.x `create_agent` and the fake model in tests. Five small tool functions call the matching `Store` method and return its result as text. The system prompt is assembled from `data/policies.md` plus the R25 behaviour lines. An in-memory checkpointer gives each `thread_id` its own history. A custom middleware logs message in, message out and each tool call, and turns a failing tool into a polite error the agent can answer. A separate small module writes and summarises JSONL lines. The terminal CLI drives the agent and prints logs. Guardrails and approval are added in Feature 3; this plan leaves their hooks free.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| `copilot/agent.py` | New | `TOOL_NAMES`, the 5 tools, system prompt, `build_agent`, logging middleware. |
| `copilot/logs.py` | New | `log_event` and `summarize_logs`. |
| `copilot/cli.py` | New | `chat`, `logs`, `logs --last 20`. |
| `tests/test_agent.py`, `tests/test_logs.py` | New | At least 8 offline tests. |
| `specs/02-agent-logs/{spec,plan,tasks}.md` | New | This feature's WHAT, HOW and steps. |
| `specs/main-spec.md` | Changed | Row 2 stage cells track the committed docs. |

## 3. Data
- Tool results are text (JSON-style strings) from the store: `get_order`, `find_products`, `check_refund`, `issue_refund`, `create_ticket`.
- Agent state is LangChain's `AgentState`: a list of messages. History is keyed by `thread_id` in the checkpointer config, one chat per thread.
- Log line shape: `{"time": "2026-12-21T14:05:09", "level": "INFO", "event": "tool_call", "thread_id": "...", ...extra}`. Extra keys per event: `message_in` → `text` (masked, ≤500), `chars`; `message_out` → `text` (masked, ≤500); `tool_call` → `tool`, `args` (masked), `ok`, `ms`; `approval` → `tool`, `decision`, `reason`; `guardrail_blocked` → `rule`, `text` (≤200); `prompt_leak_blocked` → none; `chat_flagged` → `ticket_id`; `error` → `where`, `error`.
- Summary shape: exactly `messages_in`, `messages_out`, `tool_calls`, `tool_errors`, `blocked`, `refunds_approved`, `refunds_rejected`, `errors`. A missing file yields all zeros.
- No global data: the checkpointer, store and log path are per agent instance.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| `TOOL_NAMES` | — | `["get_order", "find_products", "check_refund", "issue_refund", "create_ticket"]` | R24 |
| `get_order(order_id: str)` | order ID | order text or "not found" | R24 |
| `find_products(query: str)` | search text | up to 5 products as text | R24 |
| `check_refund(order_id: str, sku: str, reason: str)` | ID, SKU, reason | eligibility, amount, message | R24 |
| `issue_refund(order_id: str, sku: str, reason: str)` | ID, SKU, reason | refund number or error | R24 |
| `create_ticket(summary: str, category: str, priority: str, order_id: str \| None = None)` | ticket fields | ticket number or error | R24 |
| `build_agent(model, store, checkpointer=None, log_path="logs/copilot.jsonl")` | model, store, optional saver, log path | compiled agent | R24–R29, L1–L8 |
| `log_event(path, event, level="INFO", **fields)` | path, event, level, extras | the written line as a dict | L1–L6 |
| `summarize_logs(path)` | path | count dict | L7 |
| `chat`, `logs`, `logs --last 20` | CLI args | printed output | R27, L8 |

Every tool has a docstring saying what it does, when to use it and what each input means. Every function has type hints. No model is built outside `config.py`; `build_agent` uses the `model` passed in.

## 5. Screens
- `uv run python -m copilot.cli chat`: shows `...using get_order` style tool steps while working, then the final reply; `new` starts a new thread, `exit` ends.
- `uv run python -m copilot.cli logs`: prints the summary counts.
- `uv run python -m copilot.cli logs --last 20`: prints the last 20 lines in readable form.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| `test_R24_a_exact_tool_names` | R24 | `tests/test_agent.py` |
| `test_R24_b_get_order_tool_calls_store` | R24, QB-1005 | `tests/test_agent.py` |
| `test_R24_c_find_products_tool` | R24 | `tests/test_agent.py` |
| `test_R24_d_check_refund_tool` | R24, QB-1001 | `tests/test_agent.py` |
| `test_R24_e_create_ticket_tool` | R24 | `tests/test_agent.py` |
| `test_R25_policies_and_behaviour_in_prompt` | R25 | `tests/test_agent.py` |
| `test_R26_memory_is_per_thread` | R26 | `tests/test_agent.py` |
| `test_R26_new_thread_forgets` | R26 | `tests/test_agent.py` |
| `test_R27_tool_steps_before_reply` | R27 | `tests/test_agent.py` |
| `test_R28_broken_tool_does_not_crash` | R28 | `tests/test_agent.py` |
| `test_L1_jsonl_one_object_per_line` | L1 | `tests/test_logs.py` |
| `test_L2_line_has_time_level_event_thread` | L2 | `tests/test_logs.py` |
| `test_L4_masks_and_caps_text` | L4, 500-char boundary | `tests/test_logs.py` |
| `test_L5_tool_call_fields` | L5 | `tests/test_logs.py` |
| `test_L7_summary_counts` | L7 | `tests/test_logs.py` |
| `test_L7_missing_file_is_zero` | L7 | `tests/test_logs.py` |
| `test_L8_cli_prints_summary_and_last_lines` | L8 | `tests/test_logs.py` |

Tests use `tests/fakes.py` and `tmp_path`; none calls the real model or needs `.env`.

## 7. Risks
- Tool errors stop a run by default: catch them in `wrap_tool_call` and return a polite `ToolMessage` so R28 holds.
- Editing a model message can break Gemini thought signatures: change only text, never rebuild a tool-call message.
- Memory leaking between chats: pass `thread_id` in the invoke config and use one in-memory saver per agent instance.
- Logs leaking personal data: run every text and nested arg through the R5 masker before writing; the key is never a field.
- Middleware order: Feature 2 uses before_agent → wrap_tool_call → after_agent; Feature 3 will extend this order and document it in `specs/main-plan.md` §8.
- Real model latency: only the hand chat uses the key; tests stay offline.
