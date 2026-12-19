# Spec: Backend API (bonus 3)

- Feature: 06 Backend API (Part 8 contract)
- Status: Checked

> A spec says WHAT and WHY. No code, file names or libraries here.

## 1. Goal
The chat currently works only in the terminal. A small HTTP API lets other clients use the same copilot: send a message, approve or reject a pending refund, and read tickets, refunds and the log summary. The API must reuse the same agent, guardrails and logs so nothing becomes less safe over HTTP.

## 2. User stories
- As a client, I want to send a message with a thread ID, so that conversation memory works over HTTP just as it does in the chat.
- As a staff member, I want to approve or reject a pending refund through the API, so that money still needs a human decision.
- As a staff member, I want to read tickets, refunds and the log summary over HTTP, so that I can build a panel later.

## 3. Rules
- The API has five endpoints: chat, approve, tickets, refunds and logs summary.
- Chat takes a thread ID and a message. It returns the copilot's reply, or the refund details waiting for approval when the agent pauses.
- Approve takes a thread ID, a decision and a reason. It continues that same chat and logs the decision.
- Tickets, refunds and logs summary return what has happened so far in the running service.
- All guardrails and log events work through the API exactly as in the terminal chat: blocked messages get the same reply, personal data stays masked, refund limits and approval still apply, and every event is logged in the same format.
- The API is tested with an in-process HTTP client and the fake model; no API key is needed.

## 4. Acceptance criteria
- API-a: Given a POST to chat with a thread ID and a normal message, when the request is handled, then the response contains the copilot reply and the thread keeps its memory for the next message.
- API-b: Given a message that a guardrail blocks, when it is posted, then the reply is exactly the G3 sentence and no model call happens.
- API-c: Given a message that requests a refund, when the agent pauses, then chat returns the refund details as pending and no money has moved.
- API-d: Given a pending refund, when approve is called with `approve` and a reason, then the run continues, the refund is paid and an approval line is logged with the decision and reason.
- API-e: Given a pending refund, when approve is called with `reject` and a reason, then no refund is paid and the rejection is logged.
- API-f: Given tickets and refunds created through the service, when the GET endpoints are called, then they return those records.
- API-g: Given log lines from the service, when the logs-summary endpoint is called, then it returns the same counts as the terminal summary.
- API-h: Given a message containing a full phone number, when it is posted, then neither the response nor any log line contains that number in full.
- API-i: Given the test client and a fake model, when all endpoint tests run, then no real key or network call is needed.

## 5. Edge cases
- An unknown thread ID starts a fresh chat rather than reusing another thread's memory.
- Approving with no pending refund returns a clear error instead of crashing.
- A decision other than approve or reject is refused.
- Two chats with different thread IDs keep separate stores and logs, as in the terminal.
- The returned pending refund shows the order, SKU, reason and amount, all masked where needed.

## 6. Not included
- Any real payment, key handling in the client, or browser UI.
- Changing the guardrail rules or money checks for HTTP clients.
- Tracing, the change card, and deployment configuration beyond running the service locally.

## 7. Questions and answers
| Question | Answer and source |
|---|---|
| Which endpoints are required? | chat, approve, tickets, refunds, logs summary (assignment Part 8, Bonus 3). |
| Must the API keep the guardrails? | Yes, exactly as in the chat (assignment Part 8, Bonus 3). |

## 8. Change log
- v1 (2026-12-19): first version, checked against the Part 8 backend contract.
