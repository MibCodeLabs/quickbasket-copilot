# Plan: Frontend (bonus 4)

- Spec: specs/07-frontend/spec.md

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
Build a small React app with Vite in its own `frontend/` folder. It has one page with a chat area and a staff panel. All data comes from the five backend endpoints through `fetch()`; a Vite dev proxy forwards API paths to the running FastAPI service, so the browser makes same-origin requests and needs no CORS setup. No secret, `.env` value or model-provider call is present in the frontend. Python tests check the structure and safety of the source without needing Node; the production build is verified once by hand.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| `frontend/package.json` | New | React/Vite dependencies and `dev`/`build`/`preview` scripts. |
| `frontend/vite.config.js` | New | Dev proxy from API paths to the backend on port 8000. |
| `frontend/index.html` | New | Page shell. |
| `frontend/src/main.jsx` | New | React entry point. |
| `frontend/src/App.jsx` | New | Chat page and staff panel; all API calls. |
| `frontend/src/styles.css` | New | Simple styling. |
| `tests/test_frontend.py` | New | Offline structural and no-secret tests. |
| `.gitignore` | Changed | Ignore `frontend/node_modules/` and `frontend/dist/`. |
| `specs/07-frontend/{spec,plan,tasks}.md` | New | This bonus's WHAT, HOW and steps. |
| `specs/main-spec.md`, `specs/main-tasks.md` | Changed | Row 7 docs and carry-over ticks. |

## 3. Data
- Chat request/response: `{thread_id, message}` → `{reply}` or `{pending: {order_id, sku, reason, amount}}`.
- Approve request: `{thread_id, decision, reason}`; response contains the continued reply and decision.
- Panel data: arrays from `/tickets` and `/refunds`, and the count dict from `/logs/summary`.
- Thread ID is generated in the browser and kept in React state; `new` creates a fresh one.
- No application data is bundled into the frontend.

## 4. Functions
| Function | Input | Output | Rule |
|---|---|---|---|
| `sendMessage(text)` | chat text | call chat endpoint, set reply or pending | FE-b, FE-c |
| `decide(decision, reason)` | staff choice and reason | call approve endpoint, show result | FE-d |
| `loadPanel()` | none | load tickets, refunds and summary | FE-e |
| `newChat()` | none | fresh thread ID and cleared messages | FE-h |

API paths are defined once as constants. No model is created here and no key is read.

## 5. Screens
One page: left side chat with message list, input, Send and New chat; right side staff panel with pending refund details plus Approve/Reject and reason, a tickets list, a refunds list and the log summary.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| `test_frontend_files_exist` | FE-a | `tests/test_frontend.py` |
| `test_frontend_uses_only_backend_endpoints` | FE-b, FE-d, FE-e, FE-g | `tests/test_frontend.py` |
| `test_frontend_shows_pending_refund_fields` | FE-c | `tests/test_frontend.py` |
| `test_frontend_has_no_secret_or_provider_call` | FE-f | `tests/test_frontend.py` |
| `test_frontend_has_new_chat_control` | FE-h | `tests/test_frontend.py` |
| `test_frontend_package_scripts` | FE-i | `tests/test_frontend.py` |

Tests read files only; no Node required in pytest. Build is checked by hand with `npm run build`.

## 7. Risks
- Dependency on the backend running: document that the dev proxy expects port 8000; the UI shows a readable error otherwise.
- Node modules are large: ignore `node_modules/` and `dist/` and never commit them.
- Key leakage: never copy `.env` into `frontend/`, and never use `import.meta.env` for a secret.
- Guardrail bypass: the frontend only calls the API; it must never call `issue_refund` or the model directly.
