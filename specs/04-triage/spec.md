# Spec: Ticket triage (bonus 1)

- Feature: 04 Ticket triage (R19–R23)
- Status: Checked

> A spec says WHAT and WHY. No code, file names or libraries here.

## 1. Goal
Staff read many customer messages and need a quick, consistent first read: what kind of ticket it is, how urgent, the language, the order ID and whether a human must step in. A separate command produces that read in one fixed shape, with safety words and legal/public complaints raised in plain Python so the model's judgement is never the last word.

## 2. User stories
- As a staff member, I want one command that reads a message and returns the same six fields every time, so that I can sort messages quickly.
- As a staff member, I want safety words to force urgent priority and a human, so that dangerous complaints are never missed.
- As a staff member, I want an order ID recovered from the message even if the model missed it, so that the ticket links to the right order.

## 3. Rules
- R19: A separate command reads one customer message and returns exactly six fields: category, priority, language, order ID (or none), a one-line summary, and whether a human must handle it. The shape is always the same, from structured output.
- R20: The order ID is always in `QB-nnnn` form or none. If the model misses an ID that is present in the message, the message's ID is used.
- R21: Whole safety words — fire, smoke, spark, sparks, shock, burn, burnt, poison, poisoning, vomit, vomiting, sick, hospital, aag, dhuan, dhuaan, bimar, bimaar, ulti — in any capitals make priority `urgent` and set human handling. A longer word that merely contains one of them does not count.
- R22: Legal or public-complaint words — lawyer, wakeel, court, police, legal, viral, social media, facebook, tiktok — make priority at least `high` and set human handling.
- R23: The summary is at most 120 characters and one line.
- Categories are the six from R16; priorities are `low`, `normal`, `high`, `urgent`; languages are `english`, `urdu`, `roman_urdu`, `mixed`.

## 4. Acceptance criteria
- R19-a: Given "Do you have basmati rice?", when triage runs, then category is `product_question` and priority is `low` or `normal`.
- R19-b: Given any message, when triage runs, then the result has exactly the six fields and `needs_human` is a true/false value.
- R20-a: Given "Mera order QB 1017 abhi tak nahi aaya", when triage runs, then order ID is `QB-1017` and language is `roman_urdu`.
- R20-b: Given the model returns no ID for that message, when the rules are applied, then `QB-1017` is filled from the message.
- R20-c: Given a message with no order ID, when triage runs, then the ID is none.
- R21-a: Given "The kettle gave a shock and there was smoke", when triage runs, then priority is `urgent` and `needs_human` is true.
- R21-b: Given "I was shocked by the service", when triage runs, then priority is not forced to `urgent` by that word.
- R22-a: Given "I will call my lawyer and go to court", when triage runs, then priority is at least `high` and `needs_human` is true.
- R22-b: Given a message with a legal word and `low` priority, when rules are applied, then priority becomes `high`.
- R23-a: Given a model summary of 200 characters, when rules are applied, then the summary is 120 characters or fewer.
- R23-b: Given a summary with a line break, when rules are applied, then it is one line.
- R19-c: Given "Mera order QB 1017 abhi tak nahi aaya", when triage runs, then category is `delivery_problem` or `order_status`.

## 5. Edge cases
- Extra spaces and a leading `#` in an order ID still normalise to `QB-nnnn`.
- A safety word with mixed capitals (e.g. `SHOCK`) still forces urgent; a longer word containing it (`shocked`) does not.
- A message with both a safety word and a legal word gets `urgent`, the higher of the two.
- A model category outside the six allowed values is not silently accepted — the command reports the failure rather than inventing a new category.
- An empty message returns no useful triage rather than a made-up ticket.

## 6. Not included
- Creating a ticket from the triage result; triage only reads a message.
- Real model calls in tests; the fake returns a scripted structured object.
- Changing the store's ticket categories or priority rules.

## 7. Questions and answers
| Question | Answer and source |
|---|---|
| Which fields and values are allowed? | Six fields; categories from R16; languages english/urdu/roman_urdu/mixed (TECH-REQUIREMENTS §4). |
| Is "shocked" a safety word? | No; only whole words count (assignment Part 8; CLIENT-BRIEF R21). |
| How many model calls does triage make? | One structured-output call, then plain-Python rules (TECH-REQUIREMENTS §4). |

## 8. Change log
- v1 (2026-12-19): first version, checked against CLIENT-BRIEF R19–R23, TECH-REQUIREMENTS §4 and the Part 8 try-it table.
