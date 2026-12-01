import os
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from dotenv import load_dotenv

load_dotenv()
BASE_URL = os.getenv("CRM_API_URL", "http://127.0.0.1:8001").rstrip("/")


def _session() -> requests.Session:
    retry = Retry(
        total=3,
        connect=3,
        read=2,
        backoff_factor=0.4,
        status_forcelist=(500, 502, 503, 504),
        allowed_methods=frozenset(["GET"]),
        raise_on_status=False,
    )
    session = requests.Session()
    session.mount("http://", HTTPAdapter(max_retries=retry))
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


def get_customer_details(customer_id: int) -> dict:
    """Fetch a customer's name, plan, email and city from the mock CRM."""
    if type(customer_id) is not int or customer_id < 1:
        return {"ok": False, "error": "customer_id must be a positive integer."}
    try:
        response = _session().get(
            f"{BASE_URL}/customers/{customer_id}", timeout=(2, 5)
        )
        if response.status_code == 404:
            return {"ok": False, "error": f"Customer {customer_id} was not found in the CRM."}
        response.raise_for_status()
        return {"ok": True, "customer": response.json()}
    except requests.Timeout:
        return {"ok": False, "error": "The CRM service timed out. Please try again shortly."}
    except requests.RequestException:
        return {"ok": False, "error": "The CRM service is temporarily unavailable."}
