# Tasks: Support chat agent and logs (Feature 2)

- Plan: specs/02-agent-logs/plan.md
- Master queue: specs/main-tasks.md §Feature 2 (M2.1–M2.8)

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] M2.1 (R24–R29, L1–L8): Branch `feature/02-agent-logs`, write and check the spec | Files: specs/02-agent-logs/spec.md | Done when: Status Checked, committed.
- [x] M2.2a: Write the plan with exact names, log shapes and middleware order | Files: specs/02-agent-logs/plan.md | Done when: committed, no code.
- [x] M2.2b: Write this ordered task list | Files: specs/02-agent-logs/tasks.md | Done when: tests before code, each step has a Done when, committed.
- [x] Carry-over (AGENTS.md §10 exception): commit row 1 ✅, dated changelog with the PR #4 link, M1.6 ticks and feature-1 spec `Done` | Files: specs/main-spec.md, specs/main-tasks.md, specs/01-store-tools/tasks.md | Done when: PR #4 confirmed merged; own commit after spec/plan/tasks and before tests.
- [x] M2.3: Write ≥8 failing tests | Files: tests/test_agent.py, tests/test_logs.py | Done when: `uv run pytest` shows the new tests red, committed.
- [x] M2.4 (R24–R29): Implement the 5 tools, system prompt with `policies.md` and R25, `build_agent` with in-memory checkpointer, and broken-tool handling | Files: copilot/agent.py | Done when: tools run with right inputs, memory per chat, tool error does not crash.
- [x] M2.5 (L1–L8): Implement `log_event` and `summarize_logs` and the logging middleware | Files: copilot/logs.py, copilot/agent.py | Done when: masked JSONL lines per event, summary counts correct.
- [x] M2.6 (R27, L8): Implement `chat`, `logs` and `logs --last 20` | Files: copilot/cli.py | Done when: thread_id per chat, `new`/`exit`, tool steps shown, final reply after checks.
- [x] M2.7: Run the 5-message hand chat and check the log | Done when: memory works, new chat forgets, ticket created, no phone number in log.
- [x] M2.8: Set spec Status Done, PR, merge, update row 2 in main-spec.md | Done when: PR #5 merged, progress carried per AGENTS.md §10.
- [x] Last: run `uv run pytest`, confirm spec, plan, tasks and code agree | Done when: all tests green and no guardrail weakened.
