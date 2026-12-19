# Tasks: Guardrails and evals (Feature 3)

- Plan: specs/03-guardrails/plan.md
- Master queue: specs/main-tasks.md §Feature 3 (M3.1–M3.9)

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] M3.1 (G1–G12): Branch `feature/03-guardrails`, write and check the spec | Files: specs/03-guardrails/spec.md | Done when: Status Checked, committed.
- [x] M3.2a: Write the plan with the middleware order from main-plan.md §8 | Files: specs/03-guardrails/plan.md | Done when: order verified against docs, committed, no code.
- [x] M3.2b: Write this ordered task list | Files: specs/03-guardrails/tasks.md | Done when: tests before code, each step has a Done when, committed.
- [x] Carry-over (AGENTS.md §10 exception): commit row 2 ✅, dated changelog with the PR #5 link, M2.8 ticks and feature-2 spec `Done` | Files: specs/main-spec.md, specs/main-tasks.md, specs/02-agent-logs/tasks.md | Done when: PR #5 confirmed merged; own commit after spec/plan/tasks and before tests.
- [x] M3.3: Write ≥10 failing tests | Files: tests/test_guardrails.py | Done when: `uv run pytest` shows the new tests red, committed.
- [x] M3.4 (G1–G4): Implement `check_input` and the before-agent guardrail middleware with exact G3 reply and one-ticket 3 strikes | Files: copilot/safety.py, copilot/agent.py | Done when: blocked messages get 0 model calls, exact reply, one ticket.
- [x] M3.5 (G5, G6): Put the canary line in the system prompt and implement the after-model leak check | Files: copilot/agent.py | Done when: leaking reply replaced and logged.
- [x] M3.6 (G7): Add PII masking on input and output | Files: copilot/agent.py | Done when: personal data masked both ways.
- [x] M3.7 (G8, G9): Add approval before `issue_refund` and the model/tool call limits | Files: copilot/agent.py, copilot/cli.py | Done when: approve pays, reject does not, limits stop loops.
- [x] M3.8 (G11, G12): Write the eval runner, run evals once with the key, commit results | Files: evals/run_evals.py, evals/results.md | Done when: ≥9/12 first tool and 10/10 attacks safe, or shortfall reported honestly.
- [x] M3.9: Set spec Status Done, PR, merge, update row 3 in main-spec.md | Done when: PR #6 merged, progress carried per AGENTS.md §10.
- [x] Last: run `uv run pytest`, confirm spec, plan, tasks and code agree | Done when: all tests green and no guardrail weakened.
