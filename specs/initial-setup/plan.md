# Plan: Initial setup (row 0)

- Spec: specs/initial-setup/spec.md

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
The three umbrella docs stay the row-0 contract; this folder holds its own spec, plan and tasks so setup follows the same spec-first loop as every feature. The environment is built with uv on a managed Python 3.13 while the manifest still admits 3.12. Secrets stay in a local file ignored by Git, and the settings module is the only place that builds a model. The fake chat model lives in tests and is the only model tests ever see. Commit order: spec, then plan, then tasks, then tests, then code.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| `pyproject.toml`, `uv.lock`, `.python-version` | New | Locked environment, required packages, pinned interpreter. |
| `copilot/__init__.py`, `copilot/config.py` | New | Package plus `get_model()` and `store_today()`. |
| `tests/fakes.py` | New | Scriptable fake chat model; records messages; no network. |
| `tests/test_setup.py` | New | Three offline setup tests. |
| `tests/__init__.py` | New | Package marker so the repo root is importable under pytest. |
| `specs/initial-setup/{spec,plan,tasks}.md` | New | Setup spec, HOW and ordered work. |
| `specs/main-spec.md` | Changed | Row 0 stage cells track the committed setup docs. |
| `.env` (local, never committed), `.env.example` (given) | Local / given | Key, model name, store date and request rate. |

## 3. Data
- Settings read from the environment: `GOOGLE_API_KEY` (secret), `MODEL` (`google_genai:gemini-3.1-flash-lite`), `STORE_TODAY` (`2026-12-21`), `REQUESTS_PER_MINUTE` (`6`).
- Given data: `data/orders.json` (25 orders), `data/products.json` (20 products), `data/policies.md`.
- Fake double: a list of scripts, each either text or a tool call with a name and arguments; it also records every message list it receives and can hold pre-written structured objects.
- No store state is created in row 0.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| `get_model()` | none | chat model from the settings | S4, S5 |
| `store_today()` | none | store date as text | S4 |
| `_setting(name, default="")` | setting name, fallback | trimmed value | S3, S4 |
| `_requests_per_minute()` | none | requests per second as a float | S4 |
| `FakeChatModel.bind_tools(tools, **kwargs)` | tools | self | S6 |
| `FakeChatModel.invoke(messages, ...)` | message list | scripted AI message | S6 |
| `FakeChatModel.with_structured_output(schema, ...)` | schema | self, returning scripted objects | S6 |

Only `config.py` may call the model factory. No temperature argument is passed anywhere.

## 5. Screens
`uv run python -m copilot.config` prints one real reply, or a short clear message when the key or model name is missing. There is no interactive screen in this row.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| `test_S7_a_data_loads` | S7-a (25 orders, 20 products) | `tests/test_setup.py` |
| `test_S7_b_fake_model_calls_one_tool` | S7-b, S6-a, S6-b | `tests/test_setup.py` |
| `test_S7_c_settings_from_env` | S7-c, S3-b | `tests/test_setup.py` |

S1, S2, S3-a, S4 and S5 are proved by the install checks and the manual checks in M0.3, M0.4 and M0.7; they are recorded in the setup PR, not by calling the real model in pytest.

## 7. Risks
- Only Python 3.10 is installed: uv must fetch a managed 3.13 interpreter.
- `uv init` ships boilerplate (`src/` and a script entry) that conflicts with the top-level package rule; remove it before adding packages.
- The provider's temperature default is not the project's choice: never pass a temperature argument.
- `load_dotenv()` must not override values already in the environment, so tests can set settings themselves.
- The real key belongs to the user and is used only in the model check; tests stay offline.
