import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")
    return psycopg2.connect(database_url, cursor_factory=RealDictCursor, connect_timeout=5)


def get_order_status(order_id: int, logged_in_user_id: int) -> dict:
    """Return an order status only when the order belongs to the authenticated user."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT order_id, customer_id, order_date, status, shipped_at,
                              delivery_status, shipping_city
                       FROM orders WHERE order_id = %s AND user_id = %s""",
                    (order_id, logged_in_user_id),
                )
                row = cur.fetchone()
        if not row:
            return {"ok": False, "error": "Order not found, or it does not belong to your account."}
        return {"ok": True, "order": {k: (v.isoformat() if hasattr(v, "isoformat") else str(v) if k == "order_id" else v) for k, v in row.items()}}
    except (psycopg2.Error, RuntimeError):
        return {"ok": False, "error": "The order database is temporarily unavailable."}


def get_customer_orders(customer_id: int, logged_in_user_id: int) -> dict:
    """List a customer's orders, scoped to the authenticated user's own records."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT order_id, order_date, status, delivery_status, shipping_city
                       FROM orders WHERE customer_id = %s AND user_id = %s
                       ORDER BY order_date DESC LIMIT 50""",
                    (customer_id, logged_in_user_id),
                )
                rows = cur.fetchall()
        return {
            "ok": True,
            "orders": [
                {k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in row.items()}
                for row in rows
            ],
            "count": len(rows),
        }
    except (psycopg2.Error, RuntimeError):
        return {"ok": False, "error": "The order database is temporarily unavailable."}
