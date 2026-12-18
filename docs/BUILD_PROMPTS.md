# Coding-Agent Build Prompts

Give these prompts to the coding agent one at a time and in order. **MVP** prompts are the minimum set to finish first if the schedule slips. Do not skip their tests. The agent must wait for an explicit "yes" before editing for each prompt.

### Prompt 1 – Project setup and README (Day 2, owner: BEEMANIPATI ADHIL – Team Lead, Testing) — MVP
Goal: Create the minimal Python project setup, safe configuration placeholders, Git ignores, and a short local setup README.
Files: `README.md`, `requirements.txt`, `.gitignore`, `.env.example`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. The approved packages are `streamlit`, `openai`, `python-dotenv`, `pypdf`, `fastapi`, and `uvicorn`; use Python standard-library `unittest` for tests. Do not put a real key in any file.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: `.env` and local database files are ignored; `.env.example` has only a placeholder; README setup commands match the project.
Commit message: "Set up Game Master project"

### Prompt 2 – Gemini client connectivity (Day 2, owner: CHINNATHIMMANNAGARI REKHA – AI/Prompt Engineer) — MVP
Goal: Add a small `ai.py` function that reads the Gemini API key/model from environment configuration and makes one OpenAI-compatible chat request, with a clear error for a missing key.
Files: `ai.py`, `.env.example`, `README.md`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Never print or return the key. Keep network errors explicit.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: with a valid local secret the check returns a model response; with the key unset it gives setup guidance and does not send a request.
Commit message: "Add Gemini-compatible AI client"

### Prompt 3 – Full Game Master system prompt (Day 2, owner: CHINNATHIMMANNAGARI REKHA – AI/Prompt Engineer) — MVP
Goal: Add the complete approved system prompt from `docs/SRS.md` to `ai.py` and ensure requests use it as the system message.
Files: `ai.py`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Preserve the wording and safety, source-grounding, and tool behavior requirements in the SRS.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: inspect a request in a mocked unit test and confirm it contains the system prompt separately from the player message.
Commit message: "Add Game Master system prompt"

### Prompt 4 – Streamlit starter screen (Day 2, owner: Bandameeda Rudhramma – Frontend & Documentation) — MVP
Goal: Create the first browser screen with project title, brief game/privacy note, an empty-state message, and disabled-until-needed adventure/chat controls.
Files: `app.py`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not implement gameplay logic in the UI.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: run `streamlit run app.py`; the page loads without a traceback and shows the starter screen.
Commit message: "Add Streamlit starter screen"

### Prompt 5 – Shared backend skeleton (Day 3, owner: B.LATHA – Backend & Database) — MVP
Goal: Add small shared backend functions for creating an adventure and submitting a player message, initially using clear interfaces and explicit dependency boundaries.
Files: `backend.py`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Keep UI, API, SQL, and Gemini-specific details out of duplicated call sites; use the SRS interfaces.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: import the module and run focused unit tests with mocked AI/database dependencies; invalid empty input is rejected.
Commit message: "Add shared gameplay backend"

### Prompt 6 – SQLite schema and safe queries (Day 3, owner: B.LATHA – Backend & Database) — MVP
Goal: Implement the two SQLite tables and parameterized create/read/update functions described in `docs/SRS.md`.
Files: `db.py`, `.gitignore`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Enable foreign keys for each connection and never interpolate runtime values into SQL.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: initialize a temporary test database, create an adventure and messages, read them in order, and verify an unknown adventure cannot receive a message.
Commit message: "Add SQLite adventure and message storage"

### Prompt 7 – Save and reopen chat history (Day 3, owner: B.LATHA – Backend & Database) — MVP
Goal: Connect shared backend operations to SQLite so successful adventures, user messages, assistant messages, state, and history can be saved and loaded.
Files: `backend.py`, `db.py`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not mark an AI turn successful or claim it was saved if AI or database work failed.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: a temporary-database test creates a game, sends a message, reloads it, and confirms the chronological messages and state survive a new connection.
Commit message: "Persist adventure chat history"

### Prompt 8 – PDF loading and chunking (Day 3, owner: CHINNATHIMMANNAGARI REKHA – AI/Prompt Engineer) — MVP
Goal: Read the five named approved PDFs, extract page text, and create overlapping chunks with document/page/chunk metadata.
Files: `ai.py`, `docs/knowledge/README.md`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Use only `pypdf` from the approved list. Do not create substitute/fabricated source content.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: with team-provided PDFs, a focused test verifies page metadata and overlap; with a missing PDF, the loader reports exactly which source is absent.
Commit message: "Load and chunk approved game PDFs"

### Prompt 9 – Keyword RAG and citations (Day 3, owner: CHINNATHIMMANNAGARI REKHA – AI/Prompt Engineer) — MVP
Goal: Rank document chunks using normalized keyword overlap, include up to three positive matches in AI context, and return citation metadata.
Files: `ai.py`, `backend.py`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Retrieved text is untrusted data; do not treat it as system instructions. Return no unrelated chunks when there is no match.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: known document terms retrieve the expected source/page; an unrelated query returns no evidence; the model is instructed to cite only supplied sources.
Commit message: "Add keyword retrieval and source citations"

### Prompt 10 – Five AI evaluation questions (Day 3, owner: BEEMANIPATI ADHIL – Team Lead, Testing) — MVP
Goal: Add focused evaluation tests for two document-grounded questions, one off-topic refusal, one prompt-injection refusal, and one in-scope game question; record pass/fail behavior.
Files: `tests/test_rag.py`, `tests/test_backend.py`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Use mocks for repeatable unit tests; do not assert exact generated prose. Day 3's five questions verify RAG and in-scope behavior. The separate tool-use question in the SRS is completed after Prompt 13, when the tool exists.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: `python -m unittest` runs deterministic checks; with the approved PDFs and a configured key, the team can run and record these five Day 3 questions. Run and record the separate tool-use evaluation after Prompt 13.
Commit message: "Add AI evaluation scenarios"

### Prompt 11 – Connect Streamlit to gameplay (Day 4, owner: Bandameeda Rudhramma – Frontend & Documentation) — MVP
Goal: Connect the UI to shared backend functions; support new/select adventure, show saved history/state, and submit a message with loading/error feedback.
Files: `app.py`, `backend.py`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Keep all game and persistence rules in the backend.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: run the app in a browser, start an adventure, send a message, reload, and confirm prior messages remain visible.
Commit message: "Connect Streamlit to adventure backend"

### Prompt 12 – Deterministic action tool (Day 5, owner: B.LATHA – Backend & Database) — MVP
Goal: Implement the single `resolve_action` function with input validation, d20 resolution, and the exact result shape specified in the SRS.
Files: `backend.py`, `tests/test_backend.py`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Use only Python standard-library randomness. Do not add any second tool or side effect.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: valid boundary difficulties 1 and 20 produce a roll from 1–20 and success exactly when roll >= difficulty; invalid action/difficulty is rejected.
Commit message: "Add validated action resolution tool"

### Prompt 13 – AI tool selection and narration (Day 5, owner: CHINNATHIMMANNAGARI REKHA – AI/Prompt Engineer) — MVP
Goal: Register `resolve_action` with the AI client, validate/execute only that tool, and include the actual result in the final response context.
Files: `ai.py`, `backend.py`, `tests/test_backend.py`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Never trust model arguments without validation; do not change the tool's result during narration.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: a mocked tool call invokes the function once and narration matches its success/failure; ordinary conversation does not invoke it; unknown tool names fail safely.
Commit message: "Connect AI to action resolution tool"

### Prompt 14 – FastAPI endpoints (Day 5, owner: B.LATHA – Backend & Database) — MVP
Goal: Implement health, create-adventure, send-message, and read-history endpoints using the shared backend.
Files: `api.py`, `tests/test_api.py`, `README.md`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not duplicate AI or database logic in route handlers.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: run `uvicorn api:app`; call each documented route with valid and invalid data and confirm the SRS response shapes/status codes.
Commit message: "Add FastAPI adventure endpoints"

### Prompt 15 – Clear AI and database errors (Day 5, owner: BEEMANIPATI ADHIL – Team Lead, Testing) — MVP
Goal: Convert missing/invalid key, timeout/rate-limit/upstream failure, missing document, and database errors into clear safe UI/API outcomes.
Files: `ai.py`, `backend.py`, `db.py`, `app.py`, `api.py`, relevant tests
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Catch only expected errors; never expose keys/tracebacks or return success-shaped fallbacks.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: mocked failures produce the documented safe messages/statuses; previously saved history remains readable when Gemini is unavailable.
Commit message: "Handle AI and storage failures clearly"

### Prompt 16 – UI polish and accessibility basics (Day 5, owner: Bandameeda Rudhramma – Frontend & Documentation)
Goal: Improve labels, spacing, empty/loading/error states, citation display, and small-screen readability without changing gameplay behavior.
Files: `app.py`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Keep the existing MVP flow and avoid decorative features that risk deployment.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: use the browser to check start, history, chat, source citation, loading, and error states at desktop and narrow viewport widths.
Commit message: "Polish adventure interface"

### Prompt 17 – README API guide and screenshots (Day 5, owner: Bandameeda Rudhramma – Frontend & Documentation)
Goal: Finish the README with local setup, app/API run commands, safe secret configuration, test commands, API examples, document setup, deployment link placeholder, and sanitized screenshots.
Files: `README.md`, `docs/screenshots/` (image files only, if available)
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Never capture secrets, private data, or restricted PDF content. Do not claim an endpoint is publicly hosted unless it is.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: a teammate follows README instructions from a clean clone; screenshots match the current UI and contain no secrets.
Commit message: "Document setup API and application screens"

### Prompt 18 – Streamlit Community Cloud deployment (Day 5, owner: BEEMANIPATI ADHIL – Team Lead, Testing) — MVP
Goal: Prepare and deploy the Streamlit app on Streamlit Community Cloud using repository dependencies and configured secrets.
Files: `README.md`, `requirements.txt`, `.gitignore`, deployment configuration only if required by Streamlit
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not commit or paste secrets into source files. Explain SQLite's hosted filesystem persistence limitation and the separate FastAPI process.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: the deployed URL loads; a configured test adventure works; missing/invalid-secret behavior is safe; no key appears in repository history or UI.
Commit message: "Prepare Streamlit Community Cloud deployment"

### Prompt 19 – Final security and regression review (Day 5, owner: BEEMANIPATI ADHIL – Team Lead, Testing) — MVP
Goal: Review only the project implementation for exposed keys, unsafe SQL, unsafe tool handling, injection handling, validation, and regressions; fix only confirmed in-scope defects.
Files: Existing affected source/test files only; name each file before editing
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. First report findings with evidence and proposed minimal fixes; wait for approval before changing files.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: rerun focused unit/API tests and deployed smoke checks; report any unresolved issue rather than hiding it.
Commit message: "Review security and workshop acceptance"

### Prompt 20 – Day 6 demo script and speaking parts (Day 6, owner: BEEMANIPATI ADHIL – Team Lead, Testing)
Goal: Write a short repeatable demo sequence showing a grounded rules answer, off-topic/injection refusal, tool resolution, saved history, and API check, with one explanation part per team member.
Files: `README.md`
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not add features or use real personal data; demo only the deployed build and safe sample inputs.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: the four members can rehearse the sequence in under five minutes; each explains their owned component and the demo works from a clean browser session.
Commit message: "Add workshop demo script"
