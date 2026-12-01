# Week 4 Assessment – AI Support Assistant

This repository contains four related applications supplied for the Week 4 assessment:

- **Document and email API** (`task_1_email_draft`): PDF/DOCX upload, in-memory document text context, chat Q&A, and email drafting.
- **Mock CRM assistant** (`task_1_mock_crm`): Gemini function calling backed by a separate mock CRM FastAPI service.
- **PostgreSQL order assistant** (`task_2_postgres_orders`): authenticated, read-only order lookup tools.
- **React frontend** (`task_2_react_frontend`): chat UI, document upload, source display, loading/error feedback, and email draft editor.

## Architecture

![Architecture diagram](docs/architecture.png)

The submitted source currently stores extracted document text in process memory (`uploaded_documents`). **A persistent vector store is not present in the supplied project ZIP**, so the diagram labels it as a planned integration rather than claiming it is implemented. Likewise, the CRM assistant and order assistant are separate APIs; the supplied React frontend is wired to the document/email API. They can be demonstrated independently through their API endpoints.

## Requirements

- Python 3.10+ (use a version supported by the pinned packages in each project)
- Node.js and npm
- PostgreSQL for the order assistant
- A Gemini API key for live LLM calls

Do not commit `.env` files, credentials, database passwords, JWT secrets, or tokens.

## Setup – Windows PowerShell

Open a separate PowerShell terminal for each backend. From the repository root:

### 1. Document Q&A and email API (port 8000)

```powershell
cd task_1_email_draft
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and add your rotated GEMINI_API_KEY
python -m uvicorn app.main:app --reload --port 8000
```

### 2. Mock CRM service (port 8001)

Terminal A:

```powershell
cd task_1_mock_crm
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r task1_requirements.txt
python -m uvicorn crm_service.main:app --reload --port 8001
```

Terminal B (CRM assistant):

```powershell
cd task_1_mock_crm
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
# Edit .env; add GEMINI_API_KEY and confirm CRM_API_URL
python -m uvicorn app.main:app --reload --port 8003
```

### 3. PostgreSQL order assistant (port 8002)

Create a PostgreSQL database, then execute the SQL scripts in order:

1. `task_2_postgres_orders/sql/01_schema_and_seed.sql`
2. `task_2_postgres_orders/sql/02_create_readonly_user.sql`

Create the virtual environment and configure credentials:

```powershell
cd task_2_postgres_orders
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit DATABASE_URL, JWT_SECRET, DEMO_USERS_JSON and GEMINI_API_KEY
python -m uvicorn app.main:app --reload --port 8002
```

Set `JWT_SECRET` to a long random value. The application now refuses to use a hard-coded fallback secret.

### 4. React frontend (port 5173)

```powershell
cd task_2_react_frontend
npm install
Copy-Item .env.example .env
npm run dev
```

The frontend default `VITE_API_BASE` is `http://127.0.0.1:8000`. The frontend currently calls the document/email API. CRM and order APIs are independently testable at ports 8003 and 8002.

## Environment variables

| Variable | Application | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | Document/email, CRM, orders | Gemini authentication; keep private |
| `GEMINI_MODEL` | All AI services | Model identifier |
| `CRM_API_URL` | CRM assistant | Mock CRM base URL |
| `DATABASE_URL` | Order assistant | PostgreSQL connection string |
| `JWT_SECRET` | Order assistant | Signing key for bearer tokens |
| `JWT_EXPIRE_MINUTES` | Order assistant | Token lifetime |
| `DEMO_USERS_JSON` | Order assistant | Demo username/password and user ID |
| `VITE_API_BASE` | React | Document/email API URL |
| `DOC_API`, `CRM_API`, `ORDER_API` | E2E runner | Service URLs |
| `ORDER_USERNAME`, `ORDER_PASSWORD` | E2E runner | Demo login for order API |
| `E2E_DOCUMENT_FILE` | E2E runner | Path to a test PDF or DOCX |
| `DOC_Q1`–`DOC_Q3` | E2E runner | Optional document questions |
| `NOANSWER_Q1`, `NOANSWER_Q2` | E2E runner | Optional unanswerable questions |
| `CRM_Q1`, `CRM_Q2` | E2E runner | Optional CRM questions |
| `ORDER_Q1`, `ORDER_Q2` | E2E runner | Optional order questions |

## Run unit tests

From repository root:

```powershell
py -m pip install pytest requests python-dotenv
py -m pytest tests -v
```

The CRM and order tool tests use mocked HTTP/database responses. They do not require a live CRM service or PostgreSQL database.

## Run the 10 end-to-end scenarios

Start the relevant services first. Set the order demo login and a test document path in the current PowerShell session:

```powershell
$env:E2E_DOCUMENT_FILE = "C:\path\to\your\test-policy.pdf"
$env:ORDER_USERNAME = "demo"
$env:ORDER_PASSWORD = "your_demo_password"
py scripts/run_e2e.py
```

Default URLs are document/email `8000`, mock CRM `8001`, order assistant `8002`, and CRM assistant `8003`. Override them with `DOC_API`, `CRM_API`, and `ORDER_API` if needed. The runner records pass/fail-or-blocked status, response time, tools reported, HTTP status, and a short response in `test_results.csv`.

A scenario is not counted as passed if a required service, test document, or order login is missing. Review the CSV and replace the draft `TEST_REPORT.md` with the actual observed results after running the suite.

## Example questions

**Document Q&A**
- What is the purpose of this policy?
- Summarize the main process in the uploaded document.
- What steps or dates are mentioned?

**Unanswerable/refusal**
- What is the author's private phone number?
- What is the author's bank account number?

**CRM**
- What plan is customer 3 on?
- Give me the profile details for customer 1.

**Orders**
- What is the status of order 101?
- Show orders for customer 3.

**Email**
- Summarize my support request in a formal email draft.

## Test outputs

- `tests/crm/test_crm_tool.py` – CRM unit tests with mocked HTTP responses.
- `tests/orders/test_order_tool.py` – order tool unit tests with mocked database responses.
- `scripts/run_e2e.py` – 10-scenario live acceptance runner.
- `test_results.csv` – generated when the E2E runner is executed.
- `TEST_REPORT.md` – report template; fill it from the actual run.

## Security checklist

- `.env` files are excluded from this clean submission.
- `.env.example` files contain placeholders only.
- Never commit API keys, JWT signing keys, passwords, or database URLs.
- Rotate any credential that was previously committed or shared.
- Use a read-only PostgreSQL account for the order lookup service.
- `JWT_SECRET` is required; there is no hard-coded fallback key.
- Before pushing, run `git status` and inspect staged files. Check tracked files for secrets.

## Pull request and merge

1. Push this work to a feature branch, e.g. `week4-testing-docs`.
2. Open a Pull Request against `main`.
3. Review the changed files, test results, and secret scan.
4. Merge only after the checks pass and review is complete.

Example:

```powershell
git checkout -b week4-testing-docs
git add README.md TEST_REPORT.md docs tests scripts task_1_email_draft task_1_mock_crm task_2_postgres_orders task_2_react_frontend
git status
git diff --cached
git commit -m "Complete Week 4 testing and documentation"
git push -u origin week4-testing-docs
```

Create the PR in GitHub. Do not force-push or bypass secret scanning.

## Known implementation scope / limitations

- Document extraction and retrieval currently use an in-memory list, not a persistent vector database.
- The React frontend talks to the document/email API; CRM and order APIs are separate services.
- The E2E runner needs a real test document, working Gemini key, live services, and valid order demo credentials to produce meaningful live results.
