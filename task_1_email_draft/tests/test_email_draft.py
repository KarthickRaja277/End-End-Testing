from fastapi.testclient import TestClient
from app.main import app, conversation_history
from app.services import email_drafter
from app.schemas import DraftEmailResponse

client = TestClient(app)


def fake_generate_email(conversation, tone):
    assert len(conversation) <= 5
    if tone == "formal":
        return DraftEmailResponse(
            subject="Summary of your order query",
            body="Dear Rahul, your order query was reviewed. The next step is to check the delivery status."
        )
    return DraftEmailResponse(
        subject="Update on your refund request",
        body="Hi Priya, thanks for explaining the issue. The next step is to review your refund request."
    )


def test_formal_order_conversation(monkeypatch):
    conversation_history["order-test"] = [
        {"role": "user", "content": "My name is Rahul."},
        {"role": "user", "content": "My order has not arrived. Order ORD101."},
        {"role": "assistant", "content": "We can review the delivery status."},
    ]
    monkeypatch.setattr(email_drafter, "generate_email", fake_generate_email)

    response = client.post(
        "/draft-email",
        json={"session_id": "order-test", "tone": "formal"},
    )

    assert response.status_code == 200
    assert response.json()["subject"] == "Summary of your order query"
    assert "Dear Rahul" in response.json()["body"]


def test_friendly_refund_conversation(monkeypatch):
    conversation_history["refund-test"] = [
        {"role": "user", "content": "I am Priya."},
        {"role": "user", "content": "The product arrived damaged."},
        {"role": "user", "content": "I would like a refund."},
    ]
    monkeypatch.setattr(email_drafter, "generate_email", fake_generate_email)

    response = client.post(
        "/draft-email",
        json={"session_id": "refund-test", "tone": "friendly"},
    )

    assert response.status_code == 200
    assert response.json()["subject"] == "Update on your refund request"
    assert "Hi Priya" in response.json()["body"]


def test_missing_session_returns_404():
    response = client.post(
        "/draft-email",
        json={"session_id": "missing-session", "tone": "formal"},
    )
    assert response.status_code == 404
