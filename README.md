# FundaKhaya

FundaKhaya is a learning helper for high school students with:
- A Streamlit frontend for students.
- An A2A-compatible server layer for agent-to-agent integrations.

The core engine supports multiple learning modes:
- Study Pack Mode: simple explanation, summary, quiz questions, flashcards
- Explain a Hard Question: concept breakdown and guided steps
- Solve Practice Question: step-by-step solving with reasoning
- Exam Revision Mode: key points, likely questions, common mistakes, memory tips

## Student UI

The Streamlit interface is now tuned for student testing with:
- A polished hero section and clearer study-focused guidance
- Better input validation (subject required, notes required, minimum notes length)
- A one-click sample notes option for quick demos
- Cleaner result tabs with copy-friendly output for revision notes

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

3. Create your local environment file:

```powershell
Copy-Item .env.example .env
```

4. Add your `GOOGLE_API_KEY` to `.env`.
5. Keep `.env` local only. Never commit `.env` or API keys to git.

## Backend Modes

Streamlit supports two backend modes:
- `direct` (default): Streamlit calls `StudyPackService` directly.
- `a2a`: Streamlit calls the A2A server over HTTP (`/a2a/execute`).

Set these in `.env`:

```env
FUNDAKHAYA_BACKEND_MODE=direct
FUNDAKHAYA_A2A_URL=http://localhost:8010/a2a/execute
```

Legacy `FUNDAKHANYA_*` environment variable names are still accepted for backward compatibility.

In `direct` mode, `GOOGLE_API_KEY` is required in the Streamlit app environment.
In `a2a` mode, the Streamlit app uses the A2A URL and does not require a local `GOOGLE_API_KEY`.

## Run Streamlit App (Direct Mode)

1. Set:

```env
FUNDAKHAYA_BACKEND_MODE=direct
```

2. Start Streamlit:

```powershell
.\venv\Scripts\python.exe -m streamlit run app.py
```

## Run Streamlit App (A2A Mode)

1. Start the A2A server first:

```powershell
.\venv\Scripts\python.exe -m a2a_server.server
```

2. Set:

```env
FUNDAKHAYA_BACKEND_MODE=a2a
FUNDAKHAYA_A2A_URL=http://localhost:8010/a2a/execute
```

3. Start Streamlit:

```powershell
.\venv\Scripts\python.exe -m streamlit run app.py
```

Default A2A base URL is `http://127.0.0.1:8010`.

## A2A Endpoints

- `GET /.well-known/agent-card.json` - Agent Card discovery document
- `POST /a2a/execute` - Execute one skill request
- `GET /health` - Health check

Open in browser:

```text
http://127.0.0.1:8010/health
http://127.0.0.1:8010/.well-known/agent-card.json
```

Example `POST /a2a/execute` request:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8010/a2a/execute -ContentType "application/json" -Body '{"request_id":"req-1001","skill":"explain_notes","input":{"subject":"Life Sciences","notes":"Photosynthesis is the process plants use to make food from sunlight, water, and carbon dioxide."}}'
```

Example success response shape:

```json
{
  "status": "success",
  "request_id": "req-1001",
  "skill": "explain_notes",
  "result": {
    "explanation": "..."
  }
}
```

Example error response shape:

```json
{
  "status": "error",
  "request_id": "req-1001",
  "error": {
    "code": "missing_subject",
    "message": "Subject is required."
  }
}
```

## Run Tests

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests
```

## Troubleshooting A2A Mode

- If Streamlit shows an A2A connection error, confirm the server is running:
  `.\venv\Scripts\python.exe -m a2a_server.server`
- Confirm `FUNDAKHAYA_A2A_URL` points to a reachable execute endpoint.
- Check server health in browser: `http://127.0.0.1:8010/health`

