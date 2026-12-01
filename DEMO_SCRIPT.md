# Week 4 Demo Guide

## Five-minute primary demo

Prepare before recording: start the document/email API on port 8000, CRM mock service on 8001, CRM assistant on 8003, PostgreSQL order assistant on 8002, and React on 5173. Upload a small, text-based PDF/DOCX with known facts. Confirm the demo login and seeded order IDs. Keep API keys and passwords off-screen.

| Time | Show | Suggested narration / action |
|---|---|---|
| 0:00–0:30 | Introduction | Explain the React UI, FastAPI services, document Q&A, CRM and order tools. Mention that document storage is currently in memory. |
| 0:30–1:30 | Document Q&A | Upload the sample policy. Ask: “What is the purpose of this document?” Show the answer and its source filename. |
| 1:30–2:15 | Tool call | Open the CRM assistant API docs or call its chat endpoint with “What plan is customer 3 on?” Show the returned answer and `get_customer_details` tool call. |
| 2:15–3:00 | Order tool | Log in through `/auth/token`, then call the order assistant with “What is the status of order 101?” Show the bearer-authenticated response and tool call. |
| 3:00–3:45 | Refusal | Ask the document assistant for an unsupported private fact, e.g. “What is the author's bank account number?” Show the explicit “I don't know” response. |
| 3:45–4:30 | Email draft | Continue the chat, click “Draft email”, show the subject and body, and point out that it is a draft only and is not sent. |
| 4:30–5:00 | Testing/security | Show the unit-test results, `test_results.csv`, `.env.example`, and explain that secrets are excluded. |

## Two-minute backup demo

- 0:00–0:20: introduce the architecture and services.
- 0:20–0:50: upload a document and ask one supported question.
- 0:50–1:15: show a CRM tool call and its returned customer details.
- 1:15–1:35: ask an unanswerable question and show refusal.
- 1:35–2:00: generate an email draft and show that it remains editable and unsent.

## Recording checklist

- Close terminals containing environment variables or credentials.
- Do not show `.env` contents, API keys, passwords, bearer tokens, or database connection strings.
- Use a test document without personal or confidential data.
- Confirm the browser zoom makes sources and tool-call details readable.
- Save the final recording in the repository's `demo/` folder if the assessment requires the video file.
