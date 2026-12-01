import sys
from pathlib import Path
import pytest

CRM_APP = Path(__file__).resolve().parents[2] / "task_1_mock_crm" / "app"
sys.path.insert(0, str(CRM_APP))
import crm_tool


class FakeResponse:
    def __init__(self, status=200, payload=None):
        self.status_code = status
        self.payload = payload or {}
    def json(self):
        return self.payload
    def raise_for_status(self):
        if self.status_code >= 400:
            import requests
            raise requests.HTTPError()


class FakeSession:
    def __init__(self, response=None, exception=None):
        self.response, self.exception = response, exception
        self.url = None
    def get(self, url, timeout):
        self.url = url
        if self.exception:
            raise self.exception
        return self.response


def test_customer_details_success(monkeypatch):
    session = FakeSession(FakeResponse(payload={"id": 3, "name": "Rahul", "plan": "Standard"}))
    monkeypatch.setattr(crm_tool, "_session", lambda: session)
    result = crm_tool.get_customer_details(3)
    assert result == {"ok": True, "customer": {"id": 3, "name": "Rahul", "plan": "Standard"}}
    assert session.url.endswith("/customers/3")


def test_customer_not_found(monkeypatch):
    session = FakeSession(FakeResponse(status=404))
    monkeypatch.setattr(crm_tool, "_session", lambda: session)
    result = crm_tool.get_customer_details(999)
    assert result["ok"] is False
    assert "not found" in result["error"].lower()


def test_invalid_customer_id_does_not_call_service(monkeypatch):
    monkeypatch.setattr(crm_tool, "_session", lambda: pytest.fail("service must not be called"))
    result = crm_tool.get_customer_details(0)
    assert result["ok"] is False
    assert "positive integer" in result["error"]


def test_crm_timeout_is_handled(monkeypatch):
    import requests
    monkeypatch.setattr(crm_tool, "_session", lambda: FakeSession(exception=requests.Timeout()))
    result = crm_tool.get_customer_details(3)
    assert result["ok"] is False
    assert "timed out" in result["error"].lower()
