# Spec: Support chat agent and logs (Feature 2)

- Feature: 02 Support chat agent and logs (R24–R29, L1–L8)
- Status: Checked

> A spec says WHAT and WHY. No code, file names or libraries here.

## 1. Goal
Staff need a terminal chat that answers customers from real order data instead of guesses, and a log that lets them replay what happened without storing personal data. The chat must remember one conversation at a time, show its work while it runs, and survive a tool that breaks. Guardrails and money approval are added in Feature 3; this feature provides the tools, memory and logs they will use.

## 2. User stories
- As a staff member, I want the copilot to look up orders and products with tools, so that every fact is real.
- As a staff member, I want the chat to remember what we said earlier in the same conversation, so that a follow-up question makes sense.
- As a staff member, I want to see which tools it used while it works, so that I can trust the final answer.
- As a staff member, I want a masked JSONL log and a summary, so that I can audit chats and count refunds without exposing customers.

## 3. Rules
- R24: The copilot has exactly five tools: look up an order, search products, check a refund, issue a refund and create a ticket. Their inputs are fixed. Issuing a refund needs staff approval, which is added in Feature 3.
- R25: The instructions include the store policies and how to behave: use tools for every order fact and invent none; check a refund before promising it; reply in the customer's language (English, Urdu or Roman Urdu); talk only about QuickBasket; create a ticket when the problem cannot be solved.
- R26: Messages in one chat are remembered. Different chats share nothing. Staff can start a new chat at any time.
- R27: In the terminal chat, tool steps are shown while work is happening, and the final reply appears only after all checks have run. `new` starts a new chat and `exit` ends the session.
- R28: A tool that raises an error does not end the chat: the copilot apologises, offers a ticket and carries on.
- R29: The AI model and its key come only from settings, never from code.
- L1: Everything is written to one log file as one JSON object per line.
- L2: Every line has a time in ISO form, a level of INFO, WARNING or ERROR, an event name, and the chat ID when there is a chat.
- L3: The events are: message in, message out, tool call, staff decision, blocked message, leaked reply blocked, chat flagged, and error, at the levels in the client's table.
- L4: Personal data is masked in every line with the four labels; the API key is never logged; message text is cut at 500 characters.
- L5: A tool-call line records the tool, its inputs, whether it worked and how long it took in milliseconds.
- L6: A staff decision line records whether it was approved or rejected and the reason.
- L7: A summary counts messages in, messages out, tool calls, tool errors, both kinds of blocked messages, refunds approved, refunds rejected and errors. A missing log file gives all zero counts.
- L8: Staff can see the summary and the last few log lines in readable form from the terminal.

## 4. Acceptance criteria
- R24-a: Given the five tool names, when the agent is built, then exactly `get_order`, `find_products`, `check_refund`, `issue_refund` and `create_ticket` are attached.
- R24-b: Given `get_order("qb1005")`, when the tool runs, then it returns that order with status `out_for_delivery` and the masked phone.
- R24-c: Given `find_products("milk")`, when the tool runs, then it returns `F-102` with price 260.
- R24-d: Given `check_refund("QB-1001", "F-102", "damaged")`, when the tool runs, then it returns eligible with amount 520.
- R24-e: Given `create_ticket("Milk was spoiled", "refund", "high", "QB-1001")`, when the tool runs, then it returns `T-0001`.
- R25-a: Given the store policies, when the instructions are built, then they include the delivery, payment and refund policy text.
- R25-b: Given the behaviour rules, when the instructions are built, then they say to use tools for order facts, check refunds before promising them, reply in the customer's language, stay on QuickBasket topics and create a ticket for unsolved problems.
- R25-c: Given a question about an order, when the customer asks, then the answer comes from a tool result rather than an invented number.
- R26-a: Given "Where is my order qb1005?" followed by "And what was in it?", when both messages are in one chat, then the second answer uses the order from the first turn.
- R26-b: Given a new chat, when "What was my order number?" is asked, then the copilot does not know the earlier order.
- R27-a: Given a message that needs a tool, when the chat runs, then a tool step is shown before the final reply.
- R27-b: Given all checks have not finished, when the chat runs, then the final customer reply is not printed yet.
- R27-c: Given `new` and `exit`, when staff type them, then a fresh chat starts and the session ends respectively.
- R28-a: Given a tool that raises an error, when the chat continues, then the copilot apologises, offers a ticket and does not crash.
- R29-a: Given a model name and key in settings only, when the agent is built, then neither appears as a value in the agent code.
- L1-a: Given a chat with a tool call, when the log is read, then it is one JSON object per line and nothing else.
- L2-a: Given any log line, when it is parsed, then it has `time`, `level`, `event` and, for a chat, `thread_id`.
- L3-a: Given a customer message and the reply, when the log is read, then there is a `message_in` and a `message_out` line, both at INFO.
- L3-b: Given a tool call, when the log is read, then there is a `tool_call` line at INFO.
- L4-a: Given the message "My number is 0300-1234567", when it is logged, then the log contains `[PHONE]` and never the full number.
- L4-b: Given a message of 600 characters, when it is logged, then the stored text is at most 500 characters.
- L4-c: Given the settings hold an API key, when logs are read, then no key appears in any line.
- L5-a: Given a tool call that took 12 milliseconds, when the log line is read, then it names the tool, its masked inputs, `ok` true and `ms` 12.
- L6-a: Given staff approve a refund with reason "customer agreed", when the log is read, then the decision line records `approve` and that reason.
- L7-a: Given one chat with one message, one reply and one tool call, when the summary is read, then messages in and out and tool calls each count one.
- L7-b: Given a missing log file, when the summary is read, then every count is zero.
- L8-a: Given a log with several lines, when staff ask for the summary and the last few lines, then both are printed in readable form.

## 5. Edge cases
- A tool called with a bad order ID returns "not found" as text and never ends the chat.
- A message shorter than the cap is stored whole; one exactly at the cap is stored whole; one above it is cut.
- A phone number inside a tool argument is masked before the tool-call line is written.
- Two chats created at the same time keep separate message histories and separate thread IDs.
- `new` with no prior conversation is still a valid fresh chat; `exit` mid-run ends without a final reply.
- A log file containing a malformed line is counted as an error rather than crashing the summary.

## 6. Not included
- Guardrails G1–G12 and their middleware order (Feature 3), apart from the log events they will write.
- Approval before money actually moves (Feature 3), beyond recording staff decisions in the log.
- Evals, triage, backend, frontend, tracing and CI.
- Real payments, real customer data, or persistence after the program closes.

## 7. Questions and answers
| Question | Answer and source |
|---|---|
| Which tools exist, and exactly five? | `get_order`, `find_products`, `check_refund`, `issue_refund`, `create_ticket` (CLIENT-BRIEF R24). |
| Where do the model and key come from? | Settings only, never code (CLIENT-BRIEF R29). |
| Which language should the copilot use? | The customer's: English, Urdu or Roman Urdu (CLIENT-BRIEF R25). |

## 8. Change log
- v1 (2026-12-18): first version, checked against CLIENT-BRIEF R24–R29, L1–L8 and TECH-REQUIREMENTS §4–6.
