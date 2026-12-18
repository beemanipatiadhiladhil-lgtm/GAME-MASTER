# Project Game Master

An AI-powered tabletop adventure host that creates fictional missions and responds to player actions using the team's game rules.

## Table of contents

- [Requirements](#requirements)
- [Local setup](#local-setup-windows-powershell)
- [Approved game PDFs](#approved-game-pdfs)
- [Run the applications](#run-the-applications)
- [Run tests](#run-tests)
- [API examples](#api-examples)
- [Deployment](#deployment)
- [Screenshots](#screenshots)
- [Troubleshooting](#troubleshooting)

## Requirements

- Python 3.11 or newer
- A Google Gemini API key for AI features
- The five approved, text-readable game PDFs listed below

## Local setup (Windows PowerShell)

1. Create and activate a virtual environment:

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install the approved dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and replace `GEMINI_API_KEY` with your own private Gemini key. `GEMINI_MODEL` defaults to `gemini-flash-latest`. Keep `.env` private; it is ignored by Git.

4. Add the approved PDFs to `docs/knowledge/`. See [Approved game PDFs](#approved-game-pdfs).

5. Check the Gemini connection:

   ```powershell
   python -c "from ai import ask_gemini; print(ask_gemini('Reply with OK'))"
   ```

   If `GEMINI_API_KEY` is missing or still has the example placeholder, the check reports a configuration message instead of making a request.

## Approved game PDFs

Place team-approved, text-readable PDFs in `docs/knowledge/` with these exact names:

- `game_rules.pdf`
- `character_guide.pdf`
- `mission_adventure_guide.pdf`
- `game_world_guide.pdf`
- `ai_game_master_instructions.pdf`

Do not add private, confidential, or unapproved documents. Scanned image-only PDFs are not supported. Keep restricted PDFs outside Git unless the team confirms redistribution permission.

## Run the applications

Start Streamlit:

```powershell
python -m streamlit run app.py
```

Open `http://localhost:8501`.

Start FastAPI in a separate terminal:

```powershell
python -m uvicorn api:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API documentation.

## Run tests

Run the complete unit test suite:

```powershell
python -m unittest discover -s tests -v
```

The tests use mocks for Gemini, SQLite behavior, and API integration where repeatable unit checks are required.

## API examples

Health check:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/health"
```

Create an adventure:

```powershell
$body = @{ title = "The Lantern Vault" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/adventures" -Method Post -ContentType "application/json" -Body $body
```

Send a message:

```powershell
$body = @{ message = "I inspect the brass compass." } | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/adventures/<adventure-id>/messages" -Method Post -ContentType "application/json" -Body $body
```

Read history:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/adventures/<adventure-id>/messages"
```

The API uses `201` for adventure creation and `200` for message/history responses. Invalid input can return `422`, unknown adventures `404`, AI/PDF failures `503`, and database failures `500`.

## Configuration and deployment

Set `GEMINI_API_KEY` in your local `.env` file. For Streamlit Community Cloud, add it through the app's Secrets settings instead of committing it to the repository. Never share the key in screenshots, logs, or source files.

The app sends gameplay prompts to Google's Gemini service. SQLite history on Streamlit Community Cloud may not persist across redeployments. FastAPI runs as a separate service from the Streamlit app.

## Streamlit Community Cloud deployment

The workspace is not a Git repository until the team creates and pushes one to GitHub.

Before deployment:

1. Initialize Git in the project root if needed.
2. Confirm `.env`, `.venv`, `__pycache__`, local SQLite files, and cache folders are ignored.
3. Confirm no real Gemini key is present in source files or Git history.
4. Commit the approved source PDFs only when the team has permission to redistribute them. Otherwise, keep them outside Git and provide them through an approved team method.
5. Push `app.py`, `backend.py`, `ai.py`, `db.py`, `requirements.txt`, `README.md`, and the required project files to GitHub.

Deploy in Streamlit Community Cloud:

1. Sign in to Streamlit Community Cloud.
2. Choose **New app**.
3. Select the team GitHub repository and branch.
4. Set the main file path to `app.py`.
5. Open **Advanced settings** or **Secrets** and add:

   ```toml
   GEMINI_API_KEY = "replace_with_your_gemini_api_key"
   GEMINI_MODEL = "gemini-flash-latest"
   ```

   Never paste a real key into README text, source code, screenshots, or commits.

6. Deploy and test the generated Streamlit URL.

The FastAPI service is not hosted on Streamlit Community Cloud by this deployment. Streamlit and FastAPI use separate processes; deploy `api.py` separately if a public API host is required.

SQLite is local to the hosted app filesystem. Community Cloud restarts or redeployments may remove or replace hosted files, so SQLite history should be treated as non-guaranteed for production.

## Deployment verification

After deployment, verify these cases:

- The deployed page loads and shows the privacy note and empty-adventure state.
- A configured key and approved PDFs allow a test adventure to start and receive a message.
- Missing or invalid secrets produce a setup/configuration message, not a key or traceback.
- Missing or unreadable PDFs produce a source-document error.
- Saved history remains visible when a new Gemini request fails.
- No key appears in the page, browser screenshots, application logs, source files, or Git history.

Deployment URL placeholder:

```text
Streamlit app: https://your-app-name.streamlit.app
FastAPI service: https://your-api-host.example
```

## Screenshots

Sanitized screenshots can be placed in `docs/screenshots/` with names such as:

- `streamlit-empty-state.png`
- `streamlit-adventure-chat.png`
- `streamlit-error-state.png`

Before adding an image, remove secrets and restricted PDF text. Do not include Gemini keys, `.env` contents, personal information, or private document passages.

## Troubleshooting

- **`GEMINI_API_KEY is missing`**: copy `.env.example` to `.env` and replace the placeholder locally.
- **`Gemini rejected the credentials`**: verify the key in `.env` or Streamlit Secrets.
- **Missing approved game PDFs**: place all five exact filenames in `docs/knowledge/`.
- **Encrypted or scanned PDF**: provide an unlocked PDF with extractable text.
- **Could not load saved adventures**: check that SQLite can write in the project directory.
- **Port already in use**: start Streamlit on another port with `python -m streamlit run app.py --server.port 8511`.
- **API not reachable**: start FastAPI in another terminal with `python -m uvicorn api:app --reload`.

SQLite data in Streamlit Community Cloud is not guaranteed to survive app restarts or redeployments. FastAPI must be deployed separately from Streamlit.
