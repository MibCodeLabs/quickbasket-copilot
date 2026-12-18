# Tasks: Store tools and privacy (Feature 1)

- Plan: specs/01-store-tools/plan.md
- Master queue: specs/main-tasks.md §Feature 1 (M1.1–M1.6)

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] M1.1 (R1–R18): Write and check the spec with real data and limits at/below/above | Files: specs/01-store-tools/spec.md | Done when: Status Checked, committed.
- [x] M1.2a: Write the plan with exact §4–6 names, data shapes and per-criterion test plan | Files: specs/01-store-tools/plan.md | Done when: committed, no code.
- [x] M1.2b: Write this ordered task list | Files: specs/01-store-tools/tasks.md | Done when: tests before code, each step has a Done when, committed.
- [x] Carry-over (AGENTS.md §10 exception): commit row 0 ✅, dated changelog with the PR #2 link, M0.8 ticks and setup spec `Done` | Files: specs/main-spec.md, specs/main-tasks.md, specs/initial-setup/{spec,tasks}.md | Done when: PR #2 confirmed merged; change is its own commit after spec/plan/tasks and before tests.
- [x] M1.3 (R1–R18): Write ≥18 failing tests named by criterion | Files: tests/test_store.py | Done when: `uv run pytest` shows the new tests red, committed.
- [x] M1.4 (R1–R18): Implement `normalize_order_id`, `Store` and `mask_pii` | Files: copilot/store.py, copilot/safety.py | Done when: all store tests green; no model calls in store.py.
- [x] M1.5: Run the 6 hand-check calls from Part 7 | Files: — | Done when: each output matches, including `0300-*****67`, the masked QB-1018 note, day 7 eligible and day 8 not.
- [x] M1.6: Set spec Status Done, PR, merge, update row 1 in main-spec.md | Done when: green tests, PR #4 merged, progress carried per AGENTS.md §10.
- [x] Last: run `uv run pytest`, confirm the spec, plan, tasks and code agree | Done when: all tests green and no guardrail weakened.
