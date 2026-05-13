# FundaKhanya

FundaKhanya is a study helper for high school students with:
- A Streamlit frontend for students.
- An A2A-compatible server layer for agent-to-agent integrations.

The core study-pack engine is shared. Students enter a subject, paste notes, and get:
- A simple explanation
- A summary
- Quiz questions
- Flashcards

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Create your local environment file:

```powershell
Copy-Item .env.example .env
```

4. Add your `GOOGLE_API_KEY` to `.env`.

## Run Streamlit App

```powershell
streamlit run app.py
```

## Run A2A Server

```powershell
python -m a2a_server.server
```

Default base URL is `http://127.0.0.1:8010`.

## A2A Endpoints

- `GET /.well-known/agent-card.json` - Agent Card discovery document
- `POST /a2a/execute` - Execute one skill request
- `GET /health` - Health check

Example request:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8010/a2a/execute -ContentType "application/json" -Body '{"skill":"explain_notes","subject":"Life Sciences","notes":"Photosynthesis is the process plants use to make food."}'
```

## Test

```powershell
python -m unittest discover -s tests
```
