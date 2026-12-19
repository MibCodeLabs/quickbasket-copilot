# Tasks: Backend API (bonus 3)

- Plan: specs/06-backend/plan.md
- Master queue: specs/main-tasks.md §Bonuses (M6.1–M6.3)

> Each task takes 30 minutes or less. Tests before code. Tick [x] only when the check passes.

- [x] M6.1a: Branch `bonus/backend`, write and check the spec | Files: specs/06-backend/spec.md | Done when: Status Checked, committed.
- [x] M6.1b: Write the plan | Files: specs/06-backend/plan.md | Done when: committed, no code.
- [x] M6.1c: Write this ordered task list | Files: specs/06-backend/tasks.md | Done when: committed, no code.
- [x] Carry-over (AGENTS.md §10 exception): commit row 5 ✅, dated changelog with the PR #8 link, M5.1e ticks and feature-5 spec `Done` | Files: specs/main-spec.md, specs/main-tasks.md, specs/05-github-check/tasks.md | Done when: PR #8 confirmed merged; own commit after spec/plan/tasks and before tests.
- [x] M6.1d (commands): install the approved packages | Files: pyproject.toml, uv.lock | Done when: `uv add fastapi uvicorn` and `uv add --dev httpx` succeed, lock file committed.
- [x] M6.2a: Write failing TestClient tests with the fake model | Files: tests/test_api.py | Done when: `uv run pytest` shows the new tests red, committed.
- [x] M6.2b: Implement the API factory and five endpoints | Files: copilot/api.py | Done when: endpoints green, guardrails and logs identical, no key.
- [x] M6.3: PR, merge, update row 6 in main-spec.md | Done when: PR #9 merged, progress carried per AGENTS.md §10.
- [ ] Last: confirm spec, plan, tasks and code agree | Done when: all tests green and no guardrail weakened.
