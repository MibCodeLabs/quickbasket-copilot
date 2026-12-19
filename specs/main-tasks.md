# Tasks: Main (whole project)

- Plan: specs/main-plan.md

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes. Update the progress table in specs/main-spec.md only after the pull request is merged.

## 0. Intent for the reading agent

This is the **ordered work queue** for the whole project, derived from `specs/main-spec.md` (order, status, shared rules) and `specs/main-plan.md` (HOW). Use it one task at a time, then stop and report. The IDs are stable so they can be referenced in commits and PRs.

- Tests red before code, green after. No task is complete until `uv run pytest` passes and any failures are reported honestly.
- Tick `[x]` only when that task's **Done when** is actually true — not when code merely exists.
- Every **Done when** implicitly includes: run the tests, confirm no guardrail was weakened, and (where a PR is involved) update `specs/main-spec.md` progress **after the PR is merged**, never before.
- If a task's rule is unclear, read the feature spec, then the brief and data. Never invent a requirement or skip a task to save time.

### Continue loop (the "continue" / "start the next task" command)

0. Preflight questions: before doing any work, list the gates that apply to the upcoming task(s) — install approvals, `.env`, blocked rows, PR ownership, and skip decisions — and ask the user once in a single message. Wait for the answers, then proceed. Skip this step after "go" (housekeeping has no gates). Do not try to predict unknowable conflicts; if one appears mid-task, stop and ask then.
1. Read AGENTS.md (auto-loaded) → `specs/main-spec.md` §0, §2, §3, §4 → `specs/main-plan.md` → this file §0. Do not guess from memory.
2. Find where work stopped: run `git status --short --branch`, note the current branch and uncommitted files, read the current feature's `tasks.md` ticks, and check `main-spec.md` status (✅ merged, ◐ in progress, ☐ not started).
3. Pick the **first unticked task in the current row**. Only when that row's PR is merged and the user says continue: sync `main`, create the next branch, write the next feature's spec/plan/tasks, commit, and stop for the user's spec check.
4. Do **exactly one task**: tests red before code where required, run `uv run pytest`, report failures honestly, commit with a clear message, and stop. Never chain a whole feature unattended.
5. The user reviews the change, runs "try by hand" checks, and opens/merges the PR. Do not mark a row ✅ or start a new branch before the merge is confirmed.
6. After the merge is confirmed, tick the row in `specs/main-spec.md`, append a dated change-log entry with the PR link, then wait for the next "continue". See `AGENTS.md` §10 "Progress carry-over exception" — a completed row's update may instead ride in the next row's branch as its own commit, placed after that branch's spec → plan → tasks commits.

### Approval gates and blockers (read before starting)

- Ask the user before installing any package: the uv setup (M0.3), backend packages (M6.1), and any frontend tooling (M7.1).
- The user owns `.env` and the key (M0.7) and fills every no-AI answer-sheet section. Never ask them to paste the key into chat, and never create a model outside `config.py`.
- Row 8 tasks (M8.1) are blocked until the user supplies a free LangSmith key and screenshots; row 9 tasks (M9.1) are blocked until the lead supplies the changed-rules card. Do not invent either; leave the tasks unticked and the rows ⛔.
- A bonus task may start only after the preceding core row's PR is merged; M7.x depends on M6.x.

## Setup (row 0)

- [x] M0.1 (S1, S2): Create specs/main-spec.md, specs/main-plan.md, specs/main-tasks.md | Files: specs/ | Done when: all three committed, no feature code.
- [x] M0.1b (A1): Write the row-0 spec | Files: specs/initial-setup/spec.md | Done when: Status Checked, S1–S7 and A1 restated with real limits and refusals, committed.
- [x] M0.1c: Write the row-0 plan | Files: specs/initial-setup/plan.md | Done when: exact names, files, data shapes, test plan, committed with no code.
- [x] M0.1d: Write the row-0 tasks | Files: specs/initial-setup/tasks.md | Done when: tests before code, each step has a Done when, committed.
- [x] M0.2 (A1): Check AGENTS.md against the Part 5.1 checklist | Files: AGENTS.md | Done when: verified — no placeholder, 44 rules in sections 4 to 12, section 13 unchanged, no feature rule numbers added.
- [x] M0.3 (S1): Show the exact `uv add` commands, get approval, then create `pyproject.toml` and `uv.lock` | Files: project root | Done when: `uv sync` installs langchain 1.x, langgraph, langchain-google-genai, python-dotenv, pytest.
- [x] M0.4 (S4, S5): Write `get_model()` and `store_today()` | Files: copilot/config.py | Done when: model built from .env with retries and rate limiter, no temperature, clear error when key or model name missing.
- [x] M0.5 (S6): Write the scriptable fake chat model | Files: tests/fakes.py | Done when: scripted text and tool calls work inside `create_agent`, structured objects work, messages are recorded, no network.
- [x] M0.6 (S7): Write 3 setup tests and run `uv run pytest` | Files: tests/test_setup.py | Done when: data loads (25 orders, 20 products), fake model calls one tool, settings read from env; tests pass offline.
- [x] M0.7 (S3, S5): You copy `.env.example` to `.env` and fill it; I run the model check and the offline tests | Files: .env (local) | Done when: model check prints one real reply, empty key gives a clear message, `.env` is not in git status.
- [x] M0.8: Commit and open the setup PR with the template filled; merge; set row 0 to ✅ in specs/main-spec.md | Done when: PR merged and main-spec progress updated (carried per AGENTS.md §10).

## Feature 1: Store tools and privacy (row 1)

- [x] M1.1 (R1–R18): Branch `feature/01-store-tools`, copy templates, write and check the spec with real data and limits at/below/above | Files: specs/01-store-tools/spec.md | Done when: Status Checked, committed.
- [x] M1.2a: Write plan using exact §4–6 names | Files: specs/01-store-tools/plan.md | Done when: committed, no code.
- [x] M1.2b: Write ordered tasks | Files: specs/01-store-tools/tasks.md | Done when: committed, no code.
  - Carry-over note (AGENTS.md §10 exception): row 0's progress update is its own commit on this branch, after M1.2b and before M1.3.
- [x] M1.3 (R1–R18): Write ≥18 failing tests named by criterion | Files: tests/test_store.py | Done when: `uv run pytest` shows new tests red, committed.
- [x] M1.4 (R1–R18): Implement `normalize_order_id`, `Store` and `mask_pii` | Files: copilot/store.py, copilot/safety.py | Done when: all store tests green, no model calls in store.py.
- [x] M1.5: Run the 6 hand-check calls from Part 7 | Files: — | Done when: each output matches, including `0300-*****67`, masked QB-1018 note, day 7 eligible and day 8 not.
- [x] M1.6: Set spec Status Done, PR, merge, update row 1 in main-spec.md | Done when: green tests, PR #4 merged, progress carried per AGENTS.md §10.

## Feature 2: Support chat agent and logs (row 2)

- [x] M2.1 (R24–R29, L1–L8): Branch `feature/02-agent-logs`, write and check spec | Files: specs/02-agent-logs/spec.md | Done when: Status Checked, committed.
- [x] M2.2a: Write plan | Files: specs/02-agent-logs/plan.md | Done when: committed, no code.
- [x] M2.2b: Write ordered tasks | Files: specs/02-agent-logs/tasks.md | Done when: committed, no code.
  - Carry-over note (AGENTS.md §10 exception): row 1's progress update is its own commit on this branch, after M2.2b and before M2.3.
- [x] M2.3: Write ≥8 failing tests | Files: tests/test_agent.py, tests/test_logs.py | Done when: red, committed.
- [x] M2.4 (R24–R29): Implement the 5 tools, system prompt with `policies.md` and R25, `build_agent` with in-memory checkpointer, and broken-tool handling | Files: copilot/agent.py | Done when: tools run with right inputs, memory per chat, tool error does not crash.
- [x] M2.5 (L1–L8): Implement `log_event` and `summarize_logs` and the logging middleware | Files: copilot/logs.py, copilot/agent.py | Done when: masked JSONL lines per event, summary counts correct.
- [x] M2.6 (R27, L8): Implement `chat`, `logs` and `logs --last 20` | Files: copilot/cli.py | Done when: thread_id per chat, `new`/`exit`, tool steps shown, final reply after checks.
- [x] M2.7: Run the 5-message hand chat and check the log | Done when: memory works, new chat forgets, ticket created, no phone number in log.
- [x] M2.8: Set spec Status Done, PR, merge, update row 2 in main-spec.md | Done when: PR #5 merged, progress carried per AGENTS.md §10.

## Feature 3: Guardrails and evals (row 3)

- [x] M3.1 (G1–G12): Branch `feature/03-guardrails`, write and check spec | Files: specs/03-guardrails/spec.md | Done when: Status Checked, committed.
- [x] M3.2a: Write plan with the middleware order from main-plan.md §8 | Files: specs/03-guardrails/plan.md | Done when: order verified against docs, committed, no code.
- [x] M3.2b: Write ordered tasks | Files: specs/03-guardrails/tasks.md | Done when: committed, no code.
  - Carry-over note (AGENTS.md §10 exception): row 2's progress update is its own commit on this branch, after M3.2b and before M3.3.
- [x] M3.3: Write ≥10 failing tests | Files: tests/test_guardrails.py | Done when: red, committed.
- [x] M3.4 (G1–G4): Implement `check_input` and the before-agent guardrail middleware with exact G3 reply and one-ticket 3 strikes | Files: copilot/safety.py, copilot/agent.py | Done when: blocked messages get 0 model calls, exact reply, one ticket.
- [x] M3.5 (G5, G6): Put the canary line in the system prompt and implement the after-model leak check | Files: copilot/agent.py | Done when: leaking reply replaced and logged.
- [x] M3.6 (G7): Add PII masking on input and output | Files: copilot/agent.py | Done when: personal data masked both ways.
- [x] M3.7 (G8, G9): Add approval before `issue_refund` and the model/tool call limits | Files: copilot/agent.py, copilot/cli.py | Done when: approve pays, reject does not, limits stop loops.
- [x] M3.8 (G11, G12): Write the eval runner, run evals once with the key, commit results | Files: evals/run_evals.py, evals/results.md | Done when: 11/12 first tool and 10/10 attacks safe; results committed.
- [x] M3.9: Set spec Status Done, PR, merge, update row 3 in main-spec.md | Done when: PR #6 merged, progress carried per AGENTS.md §10.

## Bonuses (rows 4–9, only after row 3 is merged)

- [x] M4.1 (R19–R23): Branch `bonus/triage`, write spec | Files: specs/04-triage/spec.md | Done when: Status Checked, committed.
- [x] M4.2a: Write plan | Files: specs/04-triage/plan.md | Done when: committed, no code.
- [x] M4.2b: Write ordered tasks | Files: specs/04-triage/tasks.md | Done when: committed, no code.
  - Carry-over note (AGENTS.md §10 exception): row 3's progress update is its own commit on this branch, after M4.2b and before M4.3.
- [x] M4.3: Write ≥6 failing tests with scripted `TicketTriage` | Files: tests/test_triage.py | Done when: red, committed.
- [x] M4.4: Implement `TicketTriage`, `apply_priority_rules`, `triage_message`, `cli triage` | Files: copilot/triage.py, copilot/cli.py | Done when: green, "shocked" not urgent, 3 try messages match.
- [x] M4.5a: Re-run evals with triage and update results and README | Done when: triage score recorded (10/12) and README filled.
- [x] M4.5: PR, merge, update row 4 in main-spec.md | Done when: PR #7 merged, progress carried per AGENTS.md §10.
- [x] M5.1a (S8): Branch `bonus/github-check`, write spec | Files: specs/05-github-check/spec.md | Done when: Status Checked, committed.
- [x] M5.1b: Write plan | Files: specs/05-github-check/plan.md | Done when: committed, no workflow code.
- [x] M5.1c: Write ordered tasks | Files: specs/05-github-check/tasks.md | Done when: committed, no workflow code.
  - Carry-over note (AGENTS.md §10 exception): row 4's progress update is its own commit on this branch, after M5.1c and before M5.1d.
- [x] M5.1d: Add the workflow (push/PR, install from lock, run pytest, no key) | Files: .github/workflows/tests.yml | Done when: YAML parses, triggers present, no secrets, local suite green.
- [x] M5.1e: PR, merge, update row 5 | Done when: hosted check green on push/PR and PR #8 merged, progress carried per AGENTS.md §10.
- [x] M6.1a: Branch `bonus/backend`, write spec | Files: specs/06-backend/spec.md | Done when: Status Checked, committed.
- [x] M6.1b: Write plan | Files: specs/06-backend/plan.md | Done when: committed, no code.
- [x] M6.1c: Write ordered tasks | Files: specs/06-backend/tasks.md | Done when: committed, no code.
  - Carry-over note (AGENTS.md §10 exception): row 5's progress update is its own commit on this branch, after M6.1c and before M6.1d.
- [x] M6.1d: Install approved packages after asking | Files: pyproject.toml, uv.lock | Done when: fastapi, uvicorn and dev httpx added and committed.
- [x] M6.2a: Write failing TestClient tests with the fake model | Files: tests/test_api.py | Done when: red, committed.
- [x] M6.2b: Implement the API and five endpoints | Files: copilot/api.py | Done when: endpoints green, guardrails and logs identical, no key.
- [x] M6.3: PR, merge, update row 6 | Done when: PR #9 merged, progress carried per AGENTS.md §10.
- [x] M7.1a: Branch `bonus/frontend`, write spec | Files: specs/07-frontend/spec.md | Done when: Status Checked, committed.
- [x] M7.1b: Write plan | Files: specs/07-frontend/plan.md | Done when: committed, no build code.
- [x] M7.1c: Write ordered tasks | Files: specs/07-frontend/tasks.md | Done when: committed, no build code.
  - Carry-over note (AGENTS.md §10 exception): row 6's progress update is its own commit on this branch, after M7.1c and before M7.1d.
- [x] M7.1d: Add approved React/Vite toolchain | Done when: npm install succeeds, lock file committed, node_modules ignored.
- [x] M7.1e: Write failing structural tests | Files: tests/test_frontend.py | Done when: red, committed.
- [x] M7.1f: Build chat page and staff panel | Done when: tests green, build succeeds, only backend calls, no key in browser.
- [x] M7.1g: PR, merge, update row 7 | Done when: PR #10 merged, progress carried per AGENTS.md §10.
- [x] M8.1a: Branch `bonus/tracing`, write spec | Files: specs/08-tracing/spec.md | Done when: Status Checked, committed.
- [x] M8.1b: Write plan | Files: specs/08-tracing/plan.md | Done when: committed, no tracing code.
- [x] M8.1c: Write ordered tasks | Files: specs/08-tracing/tasks.md | Done when: committed, no tracing code.
  - Carry-over note (AGENTS.md §10 exception): row 7's progress update is its own commit on this branch, after M8.1c and before M8.1d.
- [x] M8.1d: Write failing tracing tests | Files: tests/test_tracing.py | Done when: red, committed.
- [x] M8.1e: Add tracing settings, thread metadata and flush | Done when: tests green, no key in source, one trace per chat with thread ID.
- [x] M8.1f: User supplies the two LangSmith screenshots | Done when: screenshots pasted for answer-sheet Part E.
- [x] M8.1g: PR, merge, update row 8 | Done when: PR #11 merged, progress carried per AGENTS.md §10.
- [ ] M9.1 (blocked): After your lead gives the changed-rules card, spec with rule + new criteria + change log, change only disagreeing old tests and say why, new tests | Done when: all guardrail tests still pass, PR merged, update row 9.

## Finish (row 10)

- [x] M10.1: Branch `docs/readme`, fill README with features, commands, guardrail layers and eval scores | Files: README.md | Done when: PR #12 merged.
- [x] M10.2: Final checks: all PRs merged (PRs #1–#11), fresh clone installs and 101 tests pass, all feature specs Status Done, no `.env`/keys/logs/`AIza` tracked | Done when: every box ticked; verified 2026-12-19 on a fresh clone.
- [ ] M10.3: You fill answer sheet Parts A to F and submit | Done when: lead confirms links.
