# Spec: Frontend (bonus 4)

- Feature: 07 Frontend (Part 8 contract)
- Status: Checked

> A spec says WHAT and WHY. No code, file names or libraries here.

## 1. Goal
Staff currently need the terminal or raw HTTP to talk to the copilot. A small browser app gives them a chat page and a staff panel: they can chat, see a refund waiting for approval, approve or reject it with a reason, and inspect tickets, refunds and the log summary. Every action goes through the backend; the browser never handles the model key.

## 2. User stories
- As a staff member, I want a chat page in the browser, so that I can answer customers without a terminal.
- As a staff member, I want to see a pending refund with its details and approve or reject it with a reason, so that money still needs my decision.
- As a staff member, I want a panel showing tickets, refunds and the log summary, so that I can see what has happened.

## 3. Rules
- The app has a chat page and a staff panel in the same interface.
- Chat sends a thread ID and message to the backend's chat endpoint and shows either the reply or the pending refund.
- Approve/reject sends the thread ID, decision and reason to the backend's approve endpoint; nothing is paid until that decision.
- Tickets, refunds and the log summary come from the backend's GET endpoints.
- The browser talks only to the backend. It never reads the data folder, never calls the model provider, and never holds an API key or any secret.
- The frontend uses the approved React/Vite toolchain; generated `node_modules` and build output are not committed.

## 4. Acceptance criteria
- FE-a: Given the app is served, when it opens, then both a chat area and a staff panel are visible.
- FE-b: Given a chat message and a thread ID, when it is sent, then the app calls the backend chat endpoint and displays the returned reply.
- FE-c: Given the backend returns a pending refund, when the app receives it, then order, SKU, reason and amount are displayed with approve and reject controls.
- FE-d: Given a staff decision and reason, when approve or reject is clicked, then the backend approve endpoint is called and the result is shown.
- FE-e: Given the panel is opened, when tickets, refunds and summary are requested, then all three come from the backend GET endpoints and are displayed.
- FE-f: Given the built frontend files, when they are searched, then there is no API key, no `GOOGLE_API_KEY`, no `.env` value and no direct model-provider call.
- FE-g: Given the source files, when they are searched, then every data request targets the backend and none reads `data/` directly.
- FE-h: Given a different thread ID, when chat is used, then the backend keeps that chat separate.
- FE-i: Given the toolchain, when the production build runs, then it completes and produces static files.

## 5. Edge cases
- An empty message is not sent; a pending refund with no amount still shows safe placeholder text.
- A backend error is shown as a readable message instead of crashing the page.
- Rejecting with an empty reason still sends a decision and shows the backend's response.
- The dev server runs on a different port, so requests are proxied to the backend rather than depending on browser CORS settings.

## 6. Not included
- Real payments, real customer data, or any model/provider call from the browser.
- Tracing and the change card bonuses.
- Backend changes beyond what the existing five endpoints already provide.

## 7. Questions and answers
| Question | Answer and source |
|---|---|
| What must the UI contain? | A chat page and a staff panel with approval, tickets, refunds and log summary (assignment Part 8, Bonus 4). |
| Where does data come from? | Only the backend; the key never reaches the browser (same source). |

## 8. Change log
- v1 (2026-12-19): first version, checked against the Part 8 frontend contract.
