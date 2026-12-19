# Plan: Ticket triage (bonus 1)

- Spec: specs/04-triage/spec.md

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
Read one message with a single structured-output model call into a Pydantic object with exactly six fields. Then apply the priority, order-ID and summary rules in plain Python, so safety and legal words always win regardless of the model's first answer. The CLI prints the result as one line per field. The eval runner adds a triage-category score beside the existing first-tool score, reusing the same twelve support cases. No ticket is created; triage only reads.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| `copilot/triage.py` | New | `TicketTriage`, `apply_priority_rules`, `triage_message`. |
| `copilot/cli.py` | Changed | Add `triage "message"` command. |
| `tests/test_triage.py` | New | At least 6 tests with a scripted `TicketTriage`. |
| `evals/run_evals.py`, `evals/results.md` | Changed | Add the triage category score and re-run. |
| `specs/04-triage/{spec,plan,tasks}.md` | New | This bonus's WHAT, HOW and steps. |
| `specs/main-spec.md` | Changed | Row 4 stage cells track the committed docs. |

## 3. Data
`TicketTriage` fields and types (exactly six):

| Field | Type | Notes |
|---|---|---|
| `category` | `str` | One of the six R16 categories. |
| `priority` | `str` | `low`, `normal`, `high`, `urgent`. |
| `language` | `str` | `english`, `urdu`, `roman_urdu`, `mixed`. |
| `order_id` | `str \| None` | `QB-nnnn` or `None`; defaults to `None`. |
| `summary` | `str` | One line, at most 120 characters. |
| `needs_human` | `bool` | True when a person must handle it. |

Example: `TicketTriage(category="delivery_problem", priority="normal", language="roman_urdu", order_id="QB-1017", summary="Order QB-1017 not arrived after 3 hours", needs_human=False)`.

Constants: safety words (R21) and legal/public words (R22) as tuples of whole words; category and priority sets reused from the store's R16 values.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| `TicketTriage` | six fields above | Pydantic model | R19 |
| `apply_priority_rules(triage, text)` | a `TicketTriage` and the customer message | a **new** `TicketTriage` | R20–R23 |
| `triage_message(text, model)` | message and a chat model | a `TicketTriage` | R19 |
| `triage` (CLI) | message text | printed six fields | R19 |

`triage_message` calls `model.with_structured_output(TicketTriage)` exactly once, then `apply_priority_rules`. The rules: normalise the model's order ID, else recover one from the message with the store's ID normaliser; force `urgent` and `needs_human=True` for whole-word safety matches; raise to at least `high` and set `needs_human=True` for legal/public matches; collapse the summary to one line and 120 characters. No model is created outside `config.py`; `triage_message` uses the one passed in.

## 5. Screens
`uv run python -m copilot.cli triage "Mera order QB 1017 abhi tak nahi aaya"` prints `category`, `priority`, `language`, `order_id`, `summary` and `needs_human`, one per line.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| `test_R19_six_fields_and_scripted_object` | R19 exact shape | `tests/test_triage.py` |
| `test_R20_recovers_order_id_from_message` | R20, QB 1017 | `tests/test_triage.py` |
| `test_R20_none_when_absent` | R20 none | `tests/test_triage.py` |
| `test_R21_safety_words_force_urgent` | R21 shock/smoke | `tests/test_triage.py` |
| `test_R21_shocked_is_not_a_word` | R21 whole words | `tests/test_triage.py` |
| `test_R22_legal_words_raise_to_high` | R22 | `tests/test_triage.py` |
| `test_R23_summary_cap_and_one_line` | R23, 120 chars | `tests/test_triage.py` |
| `test_triage_message_calls_structured_once` | R19 one model call | `tests/test_triage.py` |

Tests use `tests/fakes.py` with a scripted `TicketTriage`; none calls the real model or needs `.env`.

## 7. Risks
- Substring matching would wrongly flag "shocked": match whole words with a word boundary and a case-insensitive flag.
- A model may return an order ID with a leading `#` or space: reuse `normalize_order_id` rather than a new parser.
- `with_structured_output` on a model without tool support can fail; the fake supports scripted objects and the real Gemini model supports structured output.
- Re-running evals costs quota: run once after this code lands, with a long allowance for latency.
