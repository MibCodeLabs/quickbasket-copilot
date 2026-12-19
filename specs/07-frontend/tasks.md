# Tasks: Frontend (bonus 4)

- Plan: specs/07-frontend/plan.md
- Master queue: specs/main-tasks.md §Bonuses (M7.1)

> Each task takes 30 minutes or less. Tests before code. Tick [x] only when the check passes.

- [x] M7.1a: Branch `bonus/frontend`, write and check the spec | Files: specs/07-frontend/spec.md | Done when: Status Checked, committed.
- [x] M7.1b: Write the plan | Files: specs/07-frontend/plan.md | Done when: committed, no build code.
- [x] M7.1c: Write this ordered task list | Files: specs/07-frontend/tasks.md | Done when: committed, no build code.
- [x] Carry-over (AGENTS.md §10 exception): commit row 6 ✅, dated changelog with the PR #9 link, M6.3 ticks and feature-6 spec `Done` | Files: specs/main-spec.md, specs/main-tasks.md, specs/06-backend/tasks.md | Done when: PR #9 confirmed merged; own commit after spec/plan/tasks and before tests.
- [x] M7.1d (commands): add the approved React/Vite toolchain | Files: frontend/package.json, package-lock.json | Done when: npm install succeeds, lock file committed, node_modules ignored.
- [x] M7.1e: Write failing structural tests | Files: tests/test_frontend.py | Done when: `uv run pytest` shows the new tests red, committed.
- [x] M7.1f: Build the chat page and staff panel | Files: frontend/index.html, frontend/src/*, frontend/vite.config.js | Done when: tests green, build succeeds, only backend calls, no key in browser.
- [x] M7.1g: PR, merge, update row 7 in main-spec.md | Done when: PR #10 merged, progress carried per AGENTS.md §10.
- [ ] Last: confirm spec, plan, tasks and code agree | Done when: all tests green and no guardrail weakened.
