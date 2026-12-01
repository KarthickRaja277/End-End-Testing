from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, Field
from app.llm import chat_with_order_tools
from app.security import authenticate, get_current_user

app = FastAPI(title="Task 2 - PostgreSQL Order Assistant", version="1.0.0")

class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=200)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)

@app.get("/health")
def health():
    return {"status": "ok", "service": "order-assistant"}

@app.post("/auth/token")
def login(payload: LoginRequest):
    token = authenticate(payload.username, payload.password)
    if not token:
        raise HTTPException(status_code=401, detail="Incorrect username or password.")
    return {"access_token": token, "token_type": "bearer"}

@app.post("/chat")
def chat(payload: ChatRequest, current_user: dict = Depends(get_current_user)):
    try:
        return chat_with_order_tools(payload.message, logged_in_user_id=current_user["user_id"])
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception:
        raise HTTPException(status_code=502, detail="The AI service could not complete the request.")
