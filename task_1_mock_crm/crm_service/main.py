from fastapi import FastAPI, HTTPException

app = FastAPI(title="Mock CRM API", version="1.0.0")

CUSTOMERS = {
    1: {"id": 1, "name": "Priya", "plan": "Basic", "email": "priya@example.com", "city": "Chennai"},
    2: {"id": 2, "name": "Arjun", "plan": "Premium", "email": "arjun@example.com", "city": "Bengaluru"},
    3: {"id": 3, "name": "Rahul", "plan": "Standard", "email": "rahul@example.com", "city": "Mumbai"},
    4: {"id": 4, "name": "Meera", "plan": "Enterprise", "email": "meera@example.com", "city": "Hyderabad"},
    5: {"id": 5, "name": "Kavin", "plan": "Basic", "email": "kavin@example.com", "city": "Coimbatore"},
}

@app.get("/health")
def health():
    return {"status": "ok", "service": "mock-crm"}

@app.get("/customers/{customer_id}")
def get_customer(customer_id: int):
    customer = CUSTOMERS.get(customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer
