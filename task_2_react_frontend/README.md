# Task 2 – React Frontend

This is a separate React + Vite frontend project. It connects to the FastAPI backend from Task 1; it does not contain or modify that backend.

## Requirements
- Node.js and npm
- Task 1 FastAPI backend running on port 8000

## Install and run (PowerShell)
```powershell
cd C:\Users\T480\Downloads\task_2_react_frontend
npm install
npm run dev
```
Open http://localhost:5173

## Backend
Start your existing Task 1 backend in another terminal, using its own virtual environment:
```powershell
cd C:\Users\T480\Downloads\task_1_email_draft\task_1_email_draft
.\venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --port 8000
```

## CORS
In the FastAPI application, allow the development origins:
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```
For production, replace these development origins with your deployed frontend origin(s).

## API contract to verify
The frontend currently assumes:
- `POST /chat` JSON: `{ "message": "...", "session_id": "..." }`
- `POST /documents` multipart form field: `file`
- `POST /draft-email` JSON: `{ "session_id": "...", "tone": "formal" }`
- Chat response contains `answer` (or `response`/`message`), and optionally `sources` and `tool_calls`.
- Email draft response contains `subject` and `body`.

If your Task 1 Pydantic models use different request field names, update `src/services/api.js` to match them. The frontend never sends an email; it only displays the returned draft.

## Build
```powershell
npm run build
```

## Submission screenshots
Capture:
1. Chat screen showing a user message and assistant response.
2. Upload screen showing a successful PDF/DOCX upload.
3. Email draft screen showing subject and body.
