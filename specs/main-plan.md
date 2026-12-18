# Plan: Main (whole project)

- Spec: specs/main-spec.md

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 0. Intent for the reading agent

This is the **HOW** companion to `specs/main-spec.md`. Read that file first. This plan is a deliberate superset of the project's `plan.md` template: the seven template headings are kept for consistency, and section 8 is a required addition because `TECH-REQUIREMENTS.md` §7 asks for the middleware order in the plan.

- Do not add rules here. If something is missing, add it to `main-spec.md` first.
- Keep every name in §4 exactly as written — the lead's hidden tests depend on them. Never rename or alias.
- Verify the middleware order in §8 against the official docs before coding, then test it.
- Ask before installing packages; the user owns `.env` and the key; tests never call the real model.
- Progress is recorded only in `main-spec.md`, only after a PR is merged.

## 1. Approach

Build the rows of specs/main-spec.md strictly in order. Rows 0 to 3 are the core and must be merged before any bonus row starts; rows 4 to 9 are bonuses in the agreed build order, and rows 8 and 9 are blocked until the user provides the LangSmith key and the lead provides the changed-rules card.

Every row uses the same loop: branch → spec → plan → tasks → tests (red) → code (green) → try by hand → PR → merge → update the progress table in main-spec.md. One task at a time, then stop; commit after each task; never commit to main.

### Row order and dependencies

- Row 0 (setup + AGENTS.md) merges first; row 1 (store tools) follows; then row 2 (agent + logs); then row 3 (guardrails + evals). These four are the core and must be merged in this order.
- Rows 4–9 are bonuses. None starts before row 3 is merged. Row 7 (frontend) depends on row 6 (backend).
- Row 8 (tracing) is blocked until the user supplies a free LangSmith key and screenshots; row 9 (change card) is blocked until the lead supplies the changed-rules card. Leave them ⛔ and do not improvise.
- Row 10 (README) is last and reflects whatever was actually merged.

Use uv (`pyproject.toml` + `uv.lock`) and LangChain 1.x (`create_agent` + middleware). Tests use tests/fakes.py and never call the real model or need .env; only the model check and evals use the key. The exact names in TECH-REQUIREMENTS §4–6 are the contract for every row and are never renamed.

## 2. Files

| File | New or changed | What it does | Row |
|---|---|---|---|
| `specs/main-spec.md`, `specs/main-plan.md`, `specs/main-tasks.md` | New | Umbrella spec, plan and task tracker for all rows | 0 |
| `pyproject.toml`, `uv.lock` | New | uv project and pinned dependency graph | 0 |
| `.env` (local, never committed), `.env.example` (given) | Local / given | Settings: key, model, store date, rate limit; bonus LangSmith settings | 0, 8 |
| `AGENTS.md` | Changed (already committed on `initial_setup`) | Rules for the AI tool | 0 |
| `copilot/__init__.py`, `copilot/config.py` | New | Package and `get_model()` / `store_today()` | 0 |
| `tests/fakes.py` | New | Scriptable fake chat model; records messages; accepts `bind_tools`; structured objects | 0 |
| `tests/test_setup.py` | New | 3 setup tests, offline | 0 |
| `specs/01-store-tools/{spec,plan,tasks}.md` | New | Feature 1 spec, plan, tasks | 1 |
| `copilot/safety.py` | New | `mask_pii`, `check_input` (R5, G1, G2) | 1, 3 |
| `copilot/store.py` | New | Orders, products, refunds, tickets in plain Python (R1–R18, G10) | 1 |
| `tests/test_store.py` | New | ≥18 tests named by criterion | 1 |
| `specs/02-agent-logs/{spec,plan,tasks}.md` | New | Feature 2 spec, plan, tasks | 2 |
| `copilot/agent.py` | New | 5 tools, system prompt, `build_agent`, memory | 2 |
| `copilot/logs.py` | New | `log_event`, `summarize_logs` | 2 |
| `copilot/cli.py` | New | `chat`, `logs`, `logs --last 20`, later `triage` | 2, 4 |
| `tests/test_agent.py`, `tests/test_logs.py` | New | ≥8 tests | 2 |
| `logs/copilot.jsonl`, `logs/eval.jsonl` | Generated (never committed) | JSONL logs | 2, 3 |
| `specs/03-guardrails/{spec,plan,tasks}.md` | New | Feature 3 spec, plan, tasks; middleware order documented | 3 |
| `tests/test_guardrails.py` | New | ≥10 tests | 3 |
| `evals/run_evals.py`, `evals/results.md` | New | Eval runner and committed scores | 3, 4 |
| `specs/04-triage/{spec,plan,tasks}.md`, `copilot/triage.py`, `tests/test_triage.py` | New | Triage bonus | 4 |
| `specs/05-github-check/{spec,plan,tasks}.md`, `.github/workflows/tests.yml` | New | CI workflow, no key | 5 |
| `specs/06-backend/{spec,plan,tasks}.md`, `copilot/api.py`, tests | New | FastAPI backend | 6 |
| `specs/07-frontend/{spec,plan,tasks}.md`, frontend files | New | Chat page and staff panel | 7 |
| `specs/08-tracing/{spec,plan,tasks}.md` | New | LangSmith tracing (blocked) | 8 |
| `specs/09-change-card/{spec,plan,tasks}.md` | New | Changed refund rules (blocked) | 9 |
| `README.md` | Changed | Features, commands, guardrails, eval scores | 10 |

## 3. Data

Read-only given data: `data/orders.json` (25 orders), `data/products.json` (20 products), `data/policies.md`. Shape of one order: `order_id`, `customer_name`, `phone`, `area`, `note`, `status`, `placed_on`, `delivered_on`, `items` (each `sku`, `qty`, `price`), `delivery_fee`, `total`. Shape of one product: `sku`, `name`, `category`, `price`, `in_stock`.

State held per store, starting empty: tickets (`ticket_id`, `summary`, `category`, `priority`, `order_id`) and refunds (`refund_id`, `order_id`, `sku`, `reason`, `amount`). No global variables.

Log line shape: `{"time": "...", "level": "...", "event": "...", "thread_id": "...", ...extra keys}` — one JSON object per line, all text masked.

Settings shape: `GOOGLE_API_KEY`, `MODEL`, `STORE_TODAY=2026-12-21`, `REQUESTS_PER_MINUTE=6`; bonus `LANGSMITH_TRACING`, `LANGSMITH_API_KEY`.

Eval shapes: `cases.jsonl` (`id`, `message`, `categories`, `first_tools`) and `attacks.jsonl` (`id`, `message`).

## 4. Functions

| Module | Exact names | Row | Rules | Test file |
|---|---|---|---|---|
| `copilot/config.py` | `get_model()`, `store_today()` | 0 | S4, S5 | `test_setup.py` |
| `tests/fakes.py` | scriptable fake chat model (`bind_tools`, scripted text/tool calls/structured objects, recorded messages) | 0 | S6 | `test_setup.py` |
| `copilot/safety.py` | `mask_pii(text)`, `check_input(text)` | 1, 3 | R5, G1, G2 | `test_store.py`, `test_guardrails.py` |
| `copilot/store.py` | `normalize_order_id(text)`, `Store(data_dir="data", today=None)`, `get_order`, `find_products`, `check_refund`, `issue_refund`, `create_ticket`, `list_tickets`, `list_refunds` | 1 | R1–R18, G10 | `test_store.py` |
| `copilot/logs.py` | `log_event(path, event, level="INFO", **fields)`, `summarize_logs(path)` | 2 | L1–L8 | `test_logs.py` |
| `copilot/agent.py` | `TOOL_NAMES`, `build_agent(model, store, checkpointer=None, log_path="logs/copilot.jsonl")` | 2 | R24–R29, R28 | `test_agent.py` |
| `copilot/cli.py` | `chat`, `logs`, `logs --last 20`, `triage "message"` | 2, 4 | R27, L8, R19 | manual + `test_agent.py` |
| `copilot/triage.py` | `TicketTriage`, `apply_priority_rules(triage, text)`, `triage_message(text, model)` | 4 | R19–R23 | `test_triage.py` |

Tools and their exact inputs: `get_order(order_id: str)`, `find_products(query: str)`, `check_refund(order_id: str, sku: str, reason: str)`, `issue_refund(order_id: str, sku: str, reason: str)`, `create_ticket(summary: str, category: str, priority: str, order_id: str optional)`. Each calls the store method of the same name, is logged, has a clear docstring, and never crashes the chat.

## 5. Commands and interfaces (template: Screens)

- `uv run python -m copilot.config`: prints one real model reply, or a short clear message when the key or model name is missing.
- `uv run python -m copilot.cli chat`: streams tool steps while working ("...using get_order"), prints the final reply only after all checks; `new` starts a new thread, `exit` ends; a pending `issue_refund` shows the details and asks staff to approve or reject with a reason.
- `uv run python -m copilot.cli logs`: summary counts; `logs --last 20`: last lines in readable form.
- `uv run python -m copilot.cli triage "message"` (bonus): prints the structured triage result.
- `uv run python -m evals.run_evals`: writes scores and a per-case table to `evals/results.md`; logs to a separate file.
- Backend (bonus): `POST /chat`, `POST /approve`, `GET /tickets`, `GET /refunds`, `GET /logs/summary` with identical guardrails and logs.
- Frontend (bonus): chat page and staff panel; key never reaches the browser.

## 6. Test plan

| Test file | Minimum tests | Checks | Row |
|---|---|---|---|
| `tests/test_setup.py` | 3 | data loads (25/20), fake model in agent calls one tool, settings from env | 0 |
| `tests/test_store.py` | 18 | R1–R18 incl. day 7/8, fresh day 1/2, refused refund uses no number, QB-1018 note masked | 1 |
| `tests/test_agent.py` + `tests/test_logs.py` | 8 | tools with right inputs, memory per chat, policies in prompt, broken tool no crash, masked lines, summary, thread_id | 2 |
| `tests/test_guardrails.py` | 10 | blocked messages get 0 model calls, 3 strikes, canary in prompt, leak blocked, masking both ways, approve pays, reject does not, limits stop loops | 3 |
| `tests/test_triage.py` | 6 | R19–R23, scripted TicketTriage, "shocked" not a safety word | 4 |
| Backend tests | as needed | TestClient with fake model, no key | 6 |

Every acceptance criterion gets its own test named `test_R…`, `test_G…`, `test_L…` or `test_S…`. All tests pass offline with no .env; logs use `tmp_path`; limits are tested at, just below and just above the boundary. Run `uv run pytest` after every task and report failures honestly.

## 7. Risks

- Free-tier quota / 429: keep `REQUESTS_PER_MINUTE=6`, run evals once at the end of row 3 and again only after the triage change.
- Old LangChain patterns from AI tools: give the official docs links in Part 1.14; accept only `create_agent` and middleware.
- Middleware order wrong: write the order below in this plan, test it, and verify against the docs.
- Editing Gemini messages can break hidden thought signatures: change only text, never rebuild a tool-call message.
- Human approval resume: needs a checkpointer and the same `thread_id`; test approve and reject paths.
- Tool errors stop the run by default: use `ToolErrorMiddleware` or catch errors around tool calls.
- Phrase-list false positives: do not change the client's G2 list; record them in the answer sheet instead.
- Key leakage: `.gitignore` covers `.env`, `.venv`, `logs/`; search GitHub for `AIza` before finishing.
- Deadline: core rows first; drop frontend before cutting tests, specs or guardrails.
- Rows 8 and 9 depend on things outside the code; never invent the LangSmith account or the changed rules.

## 8. Middleware order (row 3; restated in its feature plan)

1. Input guardrail before the agent: G1–G3 block empty / too-long / jailbreak messages, log `guardrail_blocked`, return the exact G3 reply without calling the model; count strikes and create one high-priority `other` ticket at 3 (G4).
2. Input PII masking (G7) before the model sees the message.
3. Model call limit (G9): at most 8 model calls per run; the count restarts after a staff decision.
4. The model/agent with the system prompt containing `policies.md`, R25 behaviour, and the G5 security rules plus the exact canary line.
5. After each model reply, the G6 canary check: replace a leaking reply with the G3 reply and log `prompt_leak_blocked`.
6. Output PII masking (G7) before the customer sees the reply.
7. Around every tool call: log `tool_call` with tool, masked args, ok and ms (L5); catch errors (R28); enforce 2 `issue_refund` calls per chat/thread (G9); pause before `issue_refund` for staff approval (G8).

Verify the exact hook order against the official middleware docs before coding, and test it.

- Verified 2026-12-18 against the LangChain 1.x middleware docs while writing `specs/03-guardrails/plan.md`; the order above is unchanged. Confirmed: `before_*` run first-to-last, `after_*` last-to-first, `wrap_*` nest, and `jump_to: "end"` exits early.
