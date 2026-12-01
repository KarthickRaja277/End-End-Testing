import sys
import types
from pathlib import Path

# Keep unit tests independent of a live PostgreSQL server and driver installation.
fake_psycopg2 = types.ModuleType("psycopg2")
fake_psycopg2.Error = Exception
fake_extras = types.ModuleType("psycopg2.extras")
fake_extras.RealDictCursor = object
fake_psycopg2.extras = fake_extras
sys.modules.setdefault("psycopg2", fake_psycopg2)
sys.modules.setdefault("psycopg2.extras", fake_extras)

ORDERS_APP = Path(__file__).resolve().parents[2] / "task_2_postgres_orders" / "app"
sys.path.insert(0, str(ORDERS_APP))
import database


class FakeCursor:
    def __init__(self, one=None, many=None):
        self.one, self.many = one, many
        self.sql, self.params = None, None
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def execute(self, sql, params):
        self.sql, self.params = sql, params
    def fetchone(self): return self.one
    def fetchall(self): return self.many or []


class FakeConnection:
    def __init__(self, cursor): self.fake_cursor = cursor
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def cursor(self): return self.fake_cursor


def test_order_status_success_is_scoped_to_user(monkeypatch):
    cursor = FakeCursor(one={
        "order_id": 101, "customer_id": 3, "order_date": "2026-11-30",
        "status": "Shipped", "shipped_at": None,
        "delivery_status": "In transit", "shipping_city": "Chennai"
    })
    monkeypatch.setattr(database, "get_connection", lambda: FakeConnection(cursor))
    result = database.get_order_status(101, 7)
    assert result["ok"] is True
    assert result["order"]["order_id"] == "101"
    assert "user_id = %s" in cursor.sql
    assert cursor.params == (101, 7)


def test_order_not_owned_or_missing_returns_safe_error(monkeypatch):
    cursor = FakeCursor(one=None)
    monkeypatch.setattr(database, "get_connection", lambda: FakeConnection(cursor))
    result = database.get_order_status(101, 999)
    assert result["ok"] is False
    assert "does not belong" in result["error"]
    assert cursor.params == (101, 999)


def test_customer_orders_returns_rows_and_user_scope(monkeypatch):
    cursor = FakeCursor(many=[
        {"order_id": 102, "order_date": "2026-11-29", "status": "Delivered",
         "delivery_status": "Delivered", "shipping_city": "Chennai"}
    ])
    monkeypatch.setattr(database, "get_connection", lambda: FakeConnection(cursor))
    result = database.get_customer_orders(3, 7)
    assert result["ok"] is True
    assert result["count"] == 1
    assert result["orders"][0]["order_id"] == 102
    assert "user_id = %s" in cursor.sql
    assert cursor.params == (3, 7)


def test_database_error_is_handled(monkeypatch):
    monkeypatch.setattr(database, "get_connection", lambda: (_ for _ in ()).throw(RuntimeError("db down")))
    result = database.get_order_status(101, 7)
    assert result["ok"] is False
    assert "temporarily unavailable" in result["error"]
