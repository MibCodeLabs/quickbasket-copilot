# Tasks: Ticket triage (bonus 1)

- Plan: specs/04-triage/plan.md
- Master queue: specs/main-tasks.md §Bonuses (M4.1–M4.5)

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] M4.1 (R19–R23): Branch `bonus/triage`, write and check the spec | Files: specs/04-triage/spec.md | Done when: Status Checked, committed.
- [x] M4.2a: Write the plan with the exact `TicketTriage` contract | Files: specs/04-triage/plan.md | Done when: committed, no code.
- [x] M4.2b: Write this ordered task list | Files: specs/04-triage/tasks.md | Done when: tests before code, each step has a Done when, committed.
- [x] Carry-over (AGENTS.md §10 exception): commit row 3 ✅, dated changelog with the PR #6 link, M3.9 ticks and feature-3 spec `Done` | Files: specs/main-spec.md, specs/main-tasks.md, specs/03-guardrails/tasks.md | Done when: PR #6 confirmed merged; own commit after spec/plan/tasks and before tests.
- [x] M4.3 (R19–R23): Write ≥6 failing tests with a scripted `TicketTriage` | Files: tests/test_triage.py | Done when: `uv run pytest` shows the new tests red, committed.
- [x] M4.4: Implement `TicketTriage`, `apply_priority_rules`, `triage_message`, `cli triage` | Files: copilot/triage.py, copilot/cli.py | Done when: green, "shocked" not urgent, 3 hand-check messages match.
- [x] M4.5a: Re-run evals with triage and update results and README | Files: evals/results.md, README.md | Done when: triage score recorded (10/12) and README filled.
- [x] M4.5: PR, merge, update row 4 in main-spec.md | Done when: PR #7 merged, progress carried per AGENTS.md §10.
- [ ] Last: run `uv run pytest`, confirm spec, plan, tasks and code agree | Done when: all tests green and no guardrail weakened.
