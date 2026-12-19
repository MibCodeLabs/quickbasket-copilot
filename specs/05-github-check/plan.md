# Plan: GitHub test check (bonus 6)

- Spec: specs/05-github-check/spec.md

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
Add one hosted automation workflow that runs on push and pull request. It checks out the repository, installs the supported Python and uv, installs dependencies strictly from the committed lock file, and runs the same offline pytest command used locally. No secret, `.env` or model key is provided; tests use `tests/fakes.py`, so the run is deterministic on a fork as well.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| `.github/workflows/tests.yml` | New | The push/PR test check. |
| `specs/05-github-check/{spec,plan,tasks}.md` | New | This bonus's WHAT, HOW and steps. |
| `specs/main-spec.md`, `specs/main-tasks.md` | Changed | Row 5 docs and carry-over ticks. |

## 3. Data
- No application data is read by the workflow. The only inputs are the committed `pyproject.toml` and `uv.lock` and the test files.
- Runner settings: Ubuntu, Python 3.13 (one of the project's supported versions), uv installed by the official setup action with lock-file caching.
- No environment variables containing secrets are declared.

## 4. Functions
| Step | Input | Output | Rule |
|---|---|---|---|
| `on: [push, pull_request]` | repository event | starts the check | S8-a, S8-b |
| checkout + setup Python + setup uv | repository contents | prepared runner | S8-c |
| `uv sync --frozen` | `uv.lock` | installed packages | S8-c |
| `uv run pytest` | test files | pass/fail status | S8-c, S8-e |

There is no application code in this row; the workflow only invokes existing commands.

## 5. Screens
The repository shows a green/red "tests" status check on each push and PR, with a log of the pytest summary.

## 6. Test plan
| Check | How | Criterion |
|---|---|---|
| Workflow YAML parses and has both triggers | parse the file locally | S8-a, S8-b, S8-f |
| No secret or `.env` reference in the workflow | search the file | S8-d |
| Same command passes locally | `uv run pytest` — 81 passed | S8-c, S8-e |
| Hosted run is green on this PR | PR status check | S8-c |

No new pytest file is needed: the check runs the existing offline suite.

## 7. Risks
- A runner Python mismatch: pin 3.13 and install strictly from `uv.lock` with `--frozen`.
- Cache staleness: key the uv cache on the lock file.
- Secret leakage: never pass `GOOGLE_API_KEY` or create `.env` in the workflow; tests must stay offline.
- Workflow only runs after the PR is pushed; verify the local equivalent before pushing.
