# Week 4 – End-to-End and Unit Test Report

## Scope

The acceptance suite contains 10 required scenarios: 3 document questions, 2 unanswerable questions, 2 CRM questions, 2 order questions, and 1 email draft. The executable runner is `scripts/run_e2e.py`.

## Scenario results

**Live E2E results have not yet been recorded.** The source ZIP does not include a test PDF/DOCX, running service instances, or usable database credentials. Do not submit invented PASS results. After configuring the services, run the E2E script and paste the observed rows from `test_results.csv` into this table.

| ID | Scenario | Result | Response time (ms) | Tools used | Notes |
|---|---|---|---:|---|---|
| TC01 | Document question 1 | NOT RUN | — | Document context | Requires uploaded test document and Gemini |
| TC02 | Document question 2 | NOT RUN | — | Document context | Requires uploaded test document and Gemini |
| TC03 | Document question 3 | NOT RUN | — | Document context | Requires uploaded test document and Gemini |
| TC04 | Unanswerable question 1 | NOT RUN | — | Document context | Must return the explicit unknown response |
| TC05 | Unanswerable question 2 | NOT RUN | — | Document context | Must return the explicit unknown response |
| TC06 | CRM customer 3 | NOT RUN | — | get_customer_details | Requires CRM assistant and mock CRM |
| TC07 | CRM customer 1 | NOT RUN | — | get_customer_details | Requires CRM assistant and mock CRM |
| TC08 | Order status 101 | NOT RUN | — | get_order_status | Requires valid login and PostgreSQL seed data |
| TC09 | Customer 3 orders | NOT RUN | — | get_customer_orders | Requires valid login and PostgreSQL seed data |
| TC10 | Formal email draft | NOT RUN | — | Email drafting | Requires conversation and Gemini |

The runner also writes a SETUP row to the CSV to show whether the test document upload succeeded. This setup row is not counted as one of the ten scenarios.

## Unit tests

- CRM tool: mocked HTTP success, not-found, invalid ID, and timeout cases.
- Order tool: mocked database success, ownership restriction, customer order list, and database error cases.

Run:

```powershell
py -m pip install pytest requests python-dotenv
py -m pytest tests -v
```

Executed in the prepared submission environment: **8 passed** (`pytest -q tests`, 0.15 seconds).

## Fixes made during review

1. **CRM input validation:** changed validation to `type(customer_id) is int`, rejecting booleans as IDs (Python otherwise treats `bool` as a subclass of `int`).
2. **Order JWT secret hygiene:** removed the hard-coded fallback signing secret. The order API now requires `JWT_SECRET` to be configured.
3. **Unanswerable document response:** tightened the document Q&A system prompt to use only uploaded-document evidence and return `I don't know based on the uploaded documents.` when evidence is insufficient.

These are code-level corrections. Their runtime behavior must still be confirmed by the unit/E2E runs.

## Secrets hygiene review

- The uploaded source archive included a real-looking `.env` file in the email-draft project. It was excluded from this clean submission.
- No `.env` files are included in this submission package.
- `.env.example` files contain placeholders only.
- If the original key was committed to Git or shared publicly, rotate it before further use.
- Run `git status` and inspect staged files before pushing. Never commit `.env`, tokens, passwords, or database URLs.

## Limitations discovered

The supplied document API extracts PDF/DOCX text and keeps it in a Python in-memory list. A persistent vector store is not implemented in the uploaded projects. The CRM and order assistants are separate FastAPI applications, and the React frontend is currently wired to the document/email API only. These gaps are disclosed in the README and architecture diagram rather than being presented as completed functionality.
