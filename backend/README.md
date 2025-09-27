# Backend (FastAPI)

Prereqs
- Python 3.10+ (your project already uses it)
- Virtualenv activated (recommended: reuse .venv or create a new one)

Setup
1) Copy env file
   - In PowerShell:
     - Copy-Item .env.example .env
   - Fill in DB creds and CORS origins if needed.

2) Install deps
   - If using project root venv:
     - pip install -r backend/requirements.txt
   - Or create a new venv for backend and install there.

3) Ensure encryption key (optional)
   - If ENCRYPTION_ENABLED=true, the API will look for encryption_key.key at the project root
     (../encryption_key.key relative to backend/app). You already have one in the repo root.

Run (development)
- uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
  - Or: python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000

Test
- Open http://127.0.0.1:8000/health -> {"status":"ok"}
- Swagger UI: http://127.0.0.1:8000/docs

React usage
- Set your frontend API base:
  - VITE_API_URL=http://127.0.0.1:8000 (Vite)
  - Or REACT_APP_API_URL=http://127.0.0.1:8000 (CRA)
- CORS is enabled for http://localhost:5173 and http://localhost:3000 by default.
  Adjust CORS_ORIGINS in backend/.env if you use a different origin.
