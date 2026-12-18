# Tasks: Initial setup (row 0)

- Plan: specs/initial-setup/plan.md
- Master queue: specs/main-tasks.md §Setup (M0.1–M0.8)

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] M0.1 (S1, S2): Create the three master docs | Files: specs/main-spec.md, main-plan.md, main-tasks.md | Done when: all three committed, no feature code.
- [x] M0.1b (A1): Write this folder's spec | Files: specs/initial-setup/spec.md | Done when: Status Checked, S1–S7 and A1 restated with real limits and refusals, committed.
- [x] M0.1c: Write the plan | Files: specs/initial-setup/plan.md | Done when: exact names, files, data shapes, test plan, committed with no code.
- [x] M0.1d: Write the ordered task list | Files: specs/initial-setup/tasks.md | Done when: tests before code, each step has a Done when, committed.
- [x] M0.2 (A1): Check AGENTS.md against the Part 5.1 checklist | Files: AGENTS.md | Done when: verified — no placeholder, 44 rules in sections 4 to 12, section 13 unchanged, no feature rule numbers added.
- [x] M0.3 (S1): Show the exact `uv add` commands, get approval, then create `pyproject.toml` and `uv.lock` | Files: project root | Done when: `uv sync` installs langchain 1.x, langgraph, langchain-google-genai, python-dotenv, pytest.
- [x] M0.4 (S4, S5): Write `get_model()` and `store_today()` | Files: copilot/config.py | Done when: model built from settings with retries and rate limiter, no temperature, clear error when key or model name missing.
- [x] M0.5 (S6): Write the scriptable fake chat model | Files: tests/fakes.py | Done when: scripted text, tool calls and structured objects work in `create_agent`, messages recorded, no network.
- [x] M0.6 (S7): Write 3 setup tests and run `uv run pytest` | Files: tests/test_setup.py | Done when: data loads (25/20), fake model calls one tool, settings read from env; tests pass offline.
- [x] M0.7 (S3, S5): You copy `.env.example` to `.env` and fill it; I run the model check and the offline tests | Files: .env (local) | Done when: model check prints one real reply, empty key gives a clear message, `.env` is not in git status.
- [x] M0.8: Commit and open the setup PR with the template filled; merge; set row 0 to ✅ in specs/main-spec.md | Done when: PR merged and main-spec progress updated (carried per AGENTS.md §10).
- [ ] Last: run `uv run pytest`, set the spec status to Done | Done when: all tests are green and the row-0 spec says Done.
