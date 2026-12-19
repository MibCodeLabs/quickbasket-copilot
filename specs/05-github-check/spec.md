# Spec: GitHub test check (bonus 6)

- Feature: 05 GitHub test check (S8)
- Status: Checked

> A spec says WHAT and WHY. No code, file names or libraries here.

## 1. Goal
Every push and pull request should prove the project still installs and all tests pass, without anyone needing an API key. A hosted check catches broken imports and regressions before a lead reviews the code, and shows green status on the repository.

## 2. User stories
- As a developer, I want tests to run automatically on each push and PR, so that I know immediately if a change broke something.
- As a lead, I want a green status check with no secrets configured, so that a fork or a fresh checkout can be verified safely.

## 3. Rules
- S8: A hosted automation workflow runs on every push and pull request. It installs the project's packages from the committed lock file and runs the full test suite. It passes with no API key, no `.env` file and no other secret, because tests use the fake model only.

## 4. Acceptance criteria
- S8-a: Given a push to any branch, when the automation is listed, then a test-check run is triggered.
- S8-b: Given a pull request, when it is opened or updated, then the same test check runs.
- S8-c: Given a clean checkout with no key, when the workflow runs, then packages install from the lock file and every test passes.
- S8-d: Given no `.env` file, when the workflow runs, then no step reads a secret and no real model call is made.
- S8-e: Given the current repository state, when the suite is run locally with the same command, then all 81 tests pass offline.
- S8-f: Given the workflow file, when it is parsed, then it is valid and its triggers include both push and pull request.

## 5. Edge cases
- A pull request from a fork has no access to secrets; the check must still pass because tests need none.
- The runner starts with a different Python than a laptop; the workflow pins the project's supported version and installs from the lock file.
- No event other than push and pull request should be needed; evals and the real model are never part of this check.

## 6. Not included
- Deployment, publishing or any service that needs the API key.
- Running evals or the real chat in the workflow.
- The backend, frontend, tracing or change-card bonuses.

## 7. Questions and answers
| Question | Answer and source |
|---|---|
| What must the check do? | Install packages and run tests on every push and PR, without a key (TECH-REQUIREMENTS S8; assignment Part 8 item 6). |
| Which tests does it run? | The whole offline suite, currently 81 tests. |

## 8. Change log
- v1 (2026-12-19): first version, checked against S8 and the Part 8 bonus list.
