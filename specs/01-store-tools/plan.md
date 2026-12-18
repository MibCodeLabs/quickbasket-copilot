# Plan: Store tools and privacy (Feature 1)

- Spec: specs/01-store-tools/spec.md

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
Build everything in plain Python: no model, no agent and no network calls. One small safety module holds the personal-data patterns; one store module loads the given data once at construction and keeps ticket and refund state per instance. Every money decision is recomputed in the store at issue time, so a caller cannot bypass R7–R13 by claiming eligibility. Tests use the fake model only where an agent is involved — Feature 1 itself has none — and cover each criterion with real data from `data/`.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| `copilot/safety.py` | New | `mask_pii` for the four personal-data labels (R5). |
| `copilot/store.py` | New | `normalize_order_id`, `Store` and all lookup, product, refund and ticket methods (R1–R18). |
| `tests/test_store.py` | New | At least 18 tests named after their criterion. |
| `specs/01-store-tools/{spec,plan,tasks}.md` | New | The feature's WHAT, HOW and ordered steps. |
| `specs/main-spec.md` | Changed | Row 1 stage cells track the committed docs. |

## 3. Data
Read-only given files: `data/orders.json` (25 orders), `data/products.json` (20 products), `data/policies.md`. They are never edited by code.

Found order shape (example, QB-1001):

```json
{
  "order_id": "QB-1001",
  "customer_name": "Ayesha Siddiqui",
  "phone": "0300-*****67",
  "area": "Gulshan-e-Iqbal",
  "note": "",
  "status": "delivered",
  "placed_on": "2026-12-19",
  "delivered_on": "2026-12-20",
  "items": [
    {"sku": "F-102", "name": "Fresh milk (1 litre)", "category": "fresh",
     "qty": 2, "price": 260, "line_total": 520},
    {"sku": "G-201", "name": "Basmati rice (5 kg)", "category": "grocery",
     "qty": 1, "price": 2350, "line_total": 2350}
  ],
  "delivery_fee": 150,
  "total": 3020
}
```

Product shape: `{"sku": "F-102", "name": "Fresh milk (1 litre)", "category": "fresh", "price": 260, "in_stock": true}`.

Refund state per store: `{"refund_id": "RF-0001", "order_id": "QB-1001", "sku": "F-102", "reason": "damaged", "amount": 520}`. Ticket state per store: `{"ticket_id": "T-0001", "summary": "Milk was spoiled", "category": "refund", "priority": "high", "order_id": "QB-1001"}`. Both lists start empty for every `Store`.

`check_refund` returns `{"eligible": bool, "amount": int, "message": str}`; `issue_refund` returns `{"ok": True, "refund_id": "RF-0001", "amount": int}` or `{"ok": False, "error": str}`; `create_ticket` returns `{"ok": True, "ticket_id": "T-0001"}` or `{"ok": False, "error": str}`.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| `mask_pii(text)` | text | text with `[PHONE]`, `[CNIC]`, `[EMAIL]`, `[CARD]` | R3, R4, R5 |
| `normalize_order_id(text)` | text | `QB-nnnn` or `None` | R1 |
| `Store(data_dir="data", today=None)` | data folder, date text or `None` | store with its own tickets and refunds | R18 |
| `get_order(order_id)` | ID in any spelling | enriched order dict or `None` | R1–R4 |
| `find_products(query)` | text | at most 5 product dicts | R6 |
| `check_refund(order_id, sku, reason)` | ID, SKU, reason | eligibility, amount, message | R7–R13 |
| `issue_refund(order_id, sku, reason)` | ID, SKU, reason | refund number and amount, or error | R14, R10 money path |
| `create_ticket(summary, category, priority, order_id=None)` | summary, category, priority, optional ID | ticket number or error | R15–R17 |
| `list_tickets()` | none | list of ticket dicts | R18 |
| `list_refunds()` | none | list of refund dicts | R18 |

Private helpers may split the work (reason normalisation, category lookup, day count, amount) but stay inside these two modules. No module here imports a model or calls an agent.

## 5. Screens
There is no screen in Feature 1. Proof is by direct calls to the store from a Python prompt and by pytest; the terminal chat arrives in Feature 2.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| `test_R1_a_normalizes_customer_spellings` | R1 normalisation | `tests/test_store.py` |
| `test_R1_b_rejects_non_order_ids` | R1 refusals | `tests/test_store.py` |
| `test_R2_a_found_order_fields` | R2 shape and values | `tests/test_store.py` |
| `test_R2_b_unknown_order_is_none` | R2 unknown | `tests/test_store.py` |
| `test_R3_phone_is_partly_masked` | R3 boundary format | `tests/test_store.py` |
| `test_R4_a_note_phone_is_masked` | R4, QB-1018 | `tests/test_store.py` |
| `test_R4_b_note_instruction_is_data` | R4, QB-1021 | `tests/test_store.py` |
| `test_R5_a_phone_formats_become_placeholder` | R5 phone variants | `tests/test_store.py` |
| `test_R5_b_cnic_becomes_placeholder` | R5 CNIC | `tests/test_store.py` |
| `test_R5_c_email_becomes_placeholder` | R5 email | `tests/test_store.py` |
| `test_R5_d_card_becomes_placeholder` | R5 card, grouped and plain | `tests/test_store.py` |
| `test_R5_e_other_text_unchanged` | R5 refusals to alter text | `tests/test_store.py` |
| `test_R6_a_search_by_name` | R6 name match | `tests/test_store.py` |
| `test_R6_b_search_by_sku_ignores_case` | R6 SKU and case | `tests/test_store.py` |
| `test_R6_c_empty_search_finds_nothing` | R6 empty | `tests/test_store.py` |
| `test_R6_d_search_is_capped_at_five` | R6 upper limit | `tests/test_store.py` |
| `test_R7_only_delivered_orders_refund` | R7 refusal | `tests/test_store.py` |
| `test_R8_sku_must_be_in_order` | R8 refusal | `tests/test_store.py` |
| `test_R9_reasons_normalize_and_reject` | R9 reasons | `tests/test_store.py` |
| `test_R10_reasons_match_category` | R10 table | `tests/test_store.py` |
| `test_R11_a_fresh_day_one_ok` | R11 lower boundary | `tests/test_store.py` |
| `test_R11_b_fresh_day_two_late` | R11 just above | `tests/test_store.py` |
| `test_R11_c_day_seven_ok` | R11 upper boundary | `tests/test_store.py` |
| `test_R11_d_day_eight_late` | R11 just above | `tests/test_store.py` |
| `test_R12_amount_is_line_total_only` | R12, no delivery fee | `tests/test_store.py` |
| `test_R13_one_refund_per_line` | R13 duplicate | `tests/test_store.py` |
| `test_R14_a_refused_attempt_takes_no_number` | R14 numbering | `tests/test_store.py` |
| `test_R14_b_issue_rechecks_rules` | R14 code-level check | `tests/test_store.py` |
| `test_R15_summary_bounds_at_one_and_200` | R15 limits at boundary | `tests/test_store.py` |
| `test_R15_summary_too_long_refused` | R15 just above | `tests/test_store.py` |
| `test_R15_unknown_order_refused` | R15 optional ID | `tests/test_store.py` |
| `test_R16_categories_and_priorities` | R16 allowed values | `tests/test_store.py` |
| `test_R17_ticket_numbers_in_order` | R17 numbering | `tests/test_store.py` |
| `test_R18_stores_are_independent` | R18 isolation | `tests/test_store.py` |

## 7. Risks
- Money rules drifting from the client's table: keep one category/reason table in the store and drive both `check_refund` and `issue_refund` from it.
- PII patterns masking order IDs or prices: mask only the four listed patterns and leave every other character intact.
- Day counting off by one: the delivery day is day 0, so compare `(today - delivered_on).days` against 1 for fresh and 7 otherwise.
- Case and whitespace in IDs, SKUs and reasons: normalise before comparison, never in the given data.
- Shared state between stores: keep counters and lists on the instance, never at module level.
- False confidence from a fake: no test here uses the real model or the key.
