from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.llm import chat_with_tools

app = FastAPI(title="Task 1 - CRM Tool Assistant", version="1.0.0")

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)

@app.get("/health")
def health():
    return {"status": "ok", "service": "crm-assistant"}

@app.post("/chat")
def chat(payload: ChatRequest):
    try:
        return chat_with_tools(payload.message)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception:
        raise HTTPException(status_code=502, detail="The AI service could not complete the request.")
