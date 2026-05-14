# FundaKhanya

FundaKhanya is a study helper for high school students with:
- A Streamlit frontend for students.
- An A2A-compatible server layer for agent-to-agent integrations.

The core study-pack engine is shared. Students enter a subject, paste notes, and get:
- A simple explanation
- A summary
- Quiz questions
- Flashcards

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

## Run Streamlit App

```powershell
.\venv\Scripts\python.exe -m streamlit run app.py
```

## Run A2A Server

```powershell
.\venv\Scripts\python.exe -m a2a_server.server
```

Default base URL is `http://127.0.0.1:8010`.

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
