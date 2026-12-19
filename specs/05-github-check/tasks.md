# Tasks: GitHub test check (bonus 6)

- Plan: specs/05-github-check/plan.md
- Master queue: specs/main-tasks.md §Bonuses (M5.1)

> Each task takes 30 minutes or less. Tick [x] only when the check passes.

- [x] M5.1a (S8): Branch `bonus/github-check`, write and check the spec | Files: specs/05-github-check/spec.md | Done when: Status Checked, committed.
- [x] M5.1b: Write the plan | Files: specs/05-github-check/plan.md | Done when: committed, no workflow code.
- [x] M5.1c: Write this ordered task list | Files: specs/05-github-check/tasks.md | Done when: committed, no workflow code.
- [x] Carry-over (AGENTS.md §10 exception): commit row 4 ✅, dated changelog with the PR #7 link, M4.5 ticks and feature-4 spec `Done` | Files: specs/main-spec.md, specs/main-tasks.md, specs/04-triage/tasks.md | Done when: PR #7 confirmed merged; own commit after spec/plan/tasks and before the workflow.
- [x] M5.1d: Add the workflow that installs from `uv.lock` and runs `uv run pytest` on push and PR, with no key | Files: .github/workflows/tests.yml | Done when: YAML parses, both triggers present, no secret references, local suite green.
- [x] M5.1e: PR, merge, update row 5 in main-spec.md | Done when: hosted check green on push/PR and PR #8 merged, progress carried per AGENTS.md §10.
- [ ] Last: confirm spec, plan, tasks and workflow agree | Done when: all checks green and no guardrail weakened.
