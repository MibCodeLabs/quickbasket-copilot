# Spec: Initial setup (row 0)

- Feature: 00 Initial setup (S1–S7, A1)
- Status: Checked

> A spec says WHAT and WHY. No code, file names or libraries here.

## 1. Goal
Staff need a dependable place to run the copilot before any customer-facing feature exists. Setup gives the team one reproducible environment, a single safe place for secrets, and offline test doubles, so later work never needs a key or a network call to prove itself.

## 2. User stories
- As a developer, I want one locked dependency list, so that the copilot installs identically on every machine.
- As a developer, I want settings to come from a local file that is never published, so that a key cannot leak into the repository.
- As a tester, I want a scriptable model double, so that I can drive tool calls without spending quota or calling the real provider.

## 3. Rules
- S1: The project runs on Python 3.12 or 3.13. Every dependency is recorded in one locked manifest, and one install command reproduces the environment on a fresh machine. The agent framework is the current 1.x line with first-party tool support.
- S2: The code lives in one top-level package, with separate places for tests, specs, given data and generated logs. No starter application is shipped and no extra source level nests the package.
- S3: Settings come from a local file that is never published. A checked-in example lists every setting with no secret value in it.
- S4: One settings module builds the chat model from the configured name, retries a few times and paces calls to the configured requests-per-minute limit. It never sets the sampling temperature. A missing key or model name stops with a message a person can act on.
- S5: Running the settings module as a program makes one real call and prints the reply; with no key or model name it prints a short clear message instead of failing. This is the only check that uses the real key.
- S6: Tests use a scriptable model double that returns pre-written text or tool calls, records every message list it receives, works with the agent factory, and can also return pre-written structured objects. It never uses the network.
- S7: At least three offline tests prove that the made-up data loads (25 orders, 20 products), the double drives one tool call inside an agent, and settings are read from the environment.
- A1: The AI rule file has no placeholder, contains the full rule set in its designated sections, leaves the contract section unchanged, and adds no feature rule numbers of its own.

## 4. Acceptance criteria
- S1-a: Given only Python 3.10 is installed, when the project is initialised for 3.13, then a managed 3.13 interpreter is used and a lock file records every dependency.
- S1-b: Given the locked manifest, when a fresh install runs, then the agent framework is 1.x or newer and the graph, provider, settings and test packages are all present.
- S1-c: Given Python 3.12 is requested instead of 3.13, when the declared minimum is read, then 3.12 is accepted while 3.10 is below the supported range.
- S2-a: Given the repository root, when the folders are listed, then there is one top-level code package plus separate test, spec, data, eval and log folders, and no nested source folder.
- S3-a: Given a local settings file holding a key, when the program reads settings, then the key reaches the program and the file is absent from version control.
- S3-b: Given only the checked-in example, when an offline test runs, then no secret value is needed and no real call is made.
- S4-a: Given an empty key, when the model is requested, then it stops with a message naming the missing key and no call is made.
- S4-b: Given a key but no model name, when the model is requested, then it stops with a message naming the missing model and no call is made.
- S4-c: Given a key, a provider-prefixed model name and a limit of 6 requests per minute, when the model is built, then it carries a limiter of one request every 10 seconds and retries, with no temperature setting anywhere.
- S4-d: Given configured rates of 5, 6 and 7 requests per minute, when each is applied, then the pace is derived from the value rather than fixed in code.
- S5-a: Given no local settings file, when the settings module is run as a program, then it prints a clear configuration message and makes no network call.
- S5-b: Given valid settings, when the settings module is run as a program, then exactly one real call is made and the reply is printed.
- S6-a: Given a scripted text reply, when the double is invoked, then that exact text comes back and the message list is recorded.
- S6-b: Given a scripted tool call, when the double runs inside an agent, then the named tool is called with the scripted arguments.
- S6-c: Given a scripted structured object, when structured output is requested, then that object comes back.
- S7-a: Given the made-up data files, when the data loads, then there are 25 orders and 20 products.
- S7-b: Given the double, when the setup tests run, then one tool call happens and the test passes offline.
- S7-c: Given a setting changed in the environment, when settings are read, then the changed value is returned.
- A1-a: Given the AI rule file, when it is checked against the checklist, then there is no placeholder, the contract section is unchanged and no feature rule numbers were added.

## 5. Edge cases
- A local settings file already exists: reading it must not overwrite values already present in the environment.
- Blank spaces around a setting: values are trimmed so a key with trailing whitespace still works.
- A non-numeric or zero request rate: a safe default is used rather than a crash or an unlimited rate.
- A model name without the provider prefix: inference is best-effort, so the checked-in example keeps the prefix.
- The double receives a second turn after a tool result: it follows its script and never falls back to the network.

## 6. Not included
- Any customer-facing store, chat or guardrail code.
- Real model calls in tests.
- The contents of any local secrets file.
- Bonus backend, frontend, tracing and CI features.

## 7. Questions and answers
| Question | Answer and source |
|---|---|
| What is the store date when the setting is unset? | 2026-12-21 (TECH-REQUIREMENTS §3; main-spec §2). |
| May more than one module build a model? | No. Only the settings module may do so (TECH-REQUIREMENTS §4). |

## 8. Change log
- v1 (2026-12-18): first version, written after the environment and settings work to close the missing setup-spec folder.
