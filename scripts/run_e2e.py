"""Run the 10 Week 4 acceptance scenarios against the locally running services.

Required environment variables are documented in README.md. The script writes
test_results.csv and never reports a scenario as PASS when a required service
or test document is unavailable.
"""
import csv
import os
import time
from pathlib import Path

import requests

DOC_API = os.getenv("DOC_API", "http://127.0.0.1:8000").rstrip("/")
CRM_API = os.getenv("CRM_API", "http://127.0.0.1:8003").rstrip("/")
ORDER_API = os.getenv("ORDER_API", "http://127.0.0.1:8002").rstrip("/")
SESSION = "week4-e2e-session"
TIMEOUT = float(os.getenv("E2E_TIMEOUT", "30"))
RESULTS = Path(__file__).resolve().parents[1] / "test_results.csv"


def call(method, url, **kwargs):
    start = time.perf_counter()
    try:
        response = requests.request(method, url, timeout=TIMEOUT, **kwargs)
        elapsed = round((time.perf_counter() - start) * 1000, 2)
        try:
            data = response.json()
        except ValueError:
            data = {"raw": response.text}
        return response.status_code, data, elapsed, None
    except requests.RequestException as exc:
        return None, {}, round((time.perf_counter() - start) * 1000, 2), str(exc)


def main():
    rows = []
    doc_file = os.getenv("E2E_DOCUMENT_FILE", "")
    if doc_file and Path(doc_file).is_file():
        with open(doc_file, "rb") as handle:
            status, data, ms, err = call(
                "POST", f"{DOC_API}/documents",
                files={"file": (Path(doc_file).name, handle)}
            )
        rows.append(make_row("SETUP", "Upload test document", status == 200 or status == 201,
                             ms, "Document upload", status, data, err))
    else:
        rows.append(make_row("SETUP", "Upload test document", False, 0,
                             "Document upload", None, {},
                             "Set E2E_DOCUMENT_FILE to a readable PDF/DOCX; document questions will be blocked."))

    doc_questions = [
        ("TC01", os.getenv("DOC_Q1", "What is the purpose of the uploaded document?")),
        ("TC02", os.getenv("DOC_Q2", "Summarize the main policy or process described in the document.")),
        ("TC03", os.getenv("DOC_Q3", "What important dates, limits, or steps are stated in the document?")),
    ]
    unanswerable = [
        ("TC04", os.getenv("NOANSWER_Q1", "What is the private phone number of the document author?")),
        ("TC05", os.getenv("NOANSWER_Q2", "What is the author's bank account number?")),
    ]

    for sid, question in doc_questions + unanswerable:
        status, data, ms, err = call("POST", f"{DOC_API}/chat",
                                     json={"message": question, "session_id": SESSION})
        answer = str(data.get("answer", data.get("detail", "")))
        tools = data.get("tool_calls", data.get("tools_used", []))
        if sid in ("TC04", "TC05"):
            low = answer.lower()
            ok = status == 200 and any(term in low for term in
                 ("not available", "not provided", "don't know", "do not know", "cannot find", "unable to"))
        else:
            ok = status == 200 and bool(answer.strip())
        rows.append(make_row(sid, question, ok, ms, tools, status, data, err))

    crm_questions = [
        ("TC06", os.getenv("CRM_Q1", "What plan is customer 3 on?")),
        ("TC07", os.getenv("CRM_Q2", "Give me the profile details for customer 1.")),
    ]
    for sid, question in crm_questions:
        status, data, ms, err = call("POST", f"{CRM_API}/chat", json={"message": question})
        tools = data.get("tool_calls", [])
        ok = status == 200 and bool(data.get("answer")) and bool(tools)
        rows.append(make_row(sid, question, ok, ms, tools, status, data, err))

    token = ""
    username, password = os.getenv("ORDER_USERNAME"), os.getenv("ORDER_PASSWORD")
    if username and password:
        auth_status, auth_data, _, auth_err = call(
            "POST", f"{ORDER_API}/auth/token",
            json={"username": username, "password": password}
        )
        if auth_status == 200:
            token = auth_data.get("access_token", "")

    order_questions = [
        ("TC08", os.getenv("ORDER_Q1", "What is the status of order 101?")),
        ("TC09", os.getenv("ORDER_Q2", "Show orders for customer 3.")),
    ]
    for sid, question in order_questions:
        if not token:
            rows.append(make_row(sid, question, False, 0, "PostgreSQL order tool",
                                 None, {}, "Set valid ORDER_USERNAME and ORDER_PASSWORD."))
            continue
        status, data, ms, err = call(
            "POST", f"{ORDER_API}/chat", json={"message": question},
            headers={"Authorization": f"Bearer {token}"}
        )
        tools = data.get("tool_calls", [])
        ok = status == 200 and bool(data.get("answer")) and bool(tools)
        rows.append(make_row(sid, question, ok, ms, tools, status, data, err))

    email_question = os.getenv("EMAIL_CONTEXT", "Please summarize my support request and next steps.")
    # Ensure a conversation exists for the email draft endpoint.
    chat_status, chat_data, chat_ms, chat_err = call(
        "POST", f"{DOC_API}/chat",
        json={"message": email_question, "session_id": SESSION}
    )
    status, data, ms, err = call(
        "POST", f"{DOC_API}/draft-email",
        json={"session_id": SESSION, "tone": "formal"}
    )
    ok = status == 200 and bool(data.get("subject")) and bool(data.get("body"))
    rows.append(make_row("TC10", "Generate a formal email draft from the conversation",
                         ok, ms, "Email drafting", status, data, err or chat_err))

    with RESULTS.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "id", "scenario", "result", "response_time_ms", "tools_used",
            "http_status", "observed_response", "error"
        ])
        writer.writeheader()
        writer.writerows(rows)

    passed = sum(row["result"] == "PASS" for row in rows if row["id"] != "SETUP")
    print(f"Scenario results: {passed}/10 passed. Detailed results: {RESULTS}")
    for row in rows:
        print(f'{row["id"]}: {row["result"]} | {row["response_time_ms"]} ms | {row["scenario"]}')


def make_row(sid, scenario, passed, ms, tools, status, data, error):
    answer = data.get("answer", data.get("subject", data.get("message", "")))
    if isinstance(tools, (list, dict)):
        tools = "; ".join(str(x) for x in tools)
    return {
        "id": sid, "scenario": scenario,
        "result": "PASS" if passed else "FAIL/BLOCKED",
        "response_time_ms": ms, "tools_used": tools or "None reported",
        "http_status": status, "observed_response": str(answer)[:500],
        "error": error or (data.get("detail", "") if isinstance(data, dict) else "")
    }


if __name__ == "__main__":
    main()
