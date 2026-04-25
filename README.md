# PersonaAI

PersonaAI is a full-stack MVP that turns fragmented developer identity across GitHub, resume PDFs, and Notion into a recruiter-ready personal brand website.

## Stack

- Frontend: Next.js 15 + TypeScript
- Backend: FastAPI
- Styling: custom CSS with premium dark SaaS design

## Project Structure

```text
frontend/   Next.js app
backend/    FastAPI API
```

## Quick Start

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend expects the backend at `http://localhost:8000` by default.

## Environment Variables

### Backend

Copy `backend/.env.example` to `backend/.env` and add any keys you have:

- `GITHUB_TOKEN` for higher GitHub API rate limits
- `NOTION_TOKEN` for Notion page access

### Frontend

Copy `frontend/.env.example` to `frontend/.env.local` if you want to override the API URL.

## Current MVP Notes

- GitHub ingestion uses the public GitHub API with an optional token.
- Resume PDF extraction works from uploaded PDFs.
- Notion ingestion works when the supplied page is shared with your Notion integration and `NOTION_TOKEN` is configured.
- The AI generation layer is deterministic for now so the demo stays stable and fast.

