# Plan: Backend API (bonus 3)

- Spec: specs/06-backend/spec.md

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
Wrap the existing agent in a small FastAPI app built by a factory. The factory receives the model, a store and a log path, so tests inject the fake model and a temporary log while the real server injects `get_model()` and the default log. Each `thread_id` gets its own agent and in-memory checkpointer held on the app instance, never in a module global. Chat and approve run the same `build_agent` used by the CLI, so all guardrails and logs are identical. A pending HITL interrupt is returned as JSON and resumed by the approve endpoint.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| `copilot/api.py` | New | App factory and the five endpoints. |
| `tests/test_api.py` | New | TestClient tests with the fake model and `tmp_path`. |
| `pyproject.toml`, `uv.lock` | Changed | Add `fastapi`, `uvicorn`, and dev `httpx`. |
| `specs/06-backend/{spec,plan,tasks}.md` | New | This bonus's WHAT, HOW and steps. |
| `specs/main-spec.md`, `specs/main-tasks.md` | Changed | Row 6 docs and carry-over ticks. |

## 3. Data
- Chat request: `{"thread_id": "t-1", "message": "Where is qb1005?"}`.
- Chat response: `{"reply": "..."}` or `{"pending": {"order_id": "QB-1001", "sku": "F-102", "reason": "damaged", "amount": 520}}`.
- Approve request: `{"thread_id": "t-1", "decision": "approve" | "reject", "reason": "..."}`.
- Tickets/refunds responses: lists of the store's dicts. Logs summary: the same eight counts as `summarize_logs`.
- App state holds `agents` keyed by `thread_id` and `pending` interrupts keyed by `thread_id`; both live on the app instance and start empty.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| `create_app(model, store, log_path="logs/copilot.jsonl")` | injected model, store, log path | FastAPI app | API contract |
| `POST /chat` | `thread_id`, `message` | reply or pending refund | API-a, API-b, API-c |
| `POST /approve` | `thread_id`, `decision`, `reason` | continued reply | API-d, API-e |
| `GET /tickets` | none | ticket list | API-f |
| `GET /refunds` | none | refund list | API-f |
| `GET /logs/summary` | none | count dict | API-g |

Every endpoint uses the existing `build_agent`, `log_event` and `summarize_logs`. No model is created in `api.py`; the factory receives one. No PII is returned unmasked and no key is read by the API.

## 5. Screens
JSON over HTTP. A client POSTs to `/chat`, reads either `reply` or `pending`, and POSTs to `/approve` when a refund awaits a decision.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| `test_api_chat_uses_thread_memory` | API-a | `tests/test_api.py` |
| `test_api_blocked_message_exact_reply` | API-b | `tests/test_api.py` |
| `test_api_refund_pauses_as_pending` | API-c | `tests/test_api.py` |
| `test_api_approve_pays_and_logs` | API-d | `tests/test_api.py` |
| `test_api_reject_does_not_pay` | API-e | `tests/test_api.py` |
| `test_api_tickets_refunds_and_summary` | API-f, API-g | `tests/test_api.py` |
| `test_api_masks_phone` | API-h | `tests/test_api.py` |
| `test_api_approve_without_pending_errors` | edge case | `tests/test_api.py` |

Tests use `fastapi.testclient.TestClient`, `tests/fakes.py` and `tmp_path`; none calls the real model.

## 7. Risks
- Module globals would leak chats between app instances: keep state on the factory-created app.
- HITL resume needs the same `thread_id` and checkpointer: store both with the pending interrupt.
- TestClient needs `httpx`: install it as a dev dependency before running the tests.
- Guardrails must not be bypassed for HTTP: always go through `build_agent`, never call the store's `issue_refund` directly from an endpoint.
