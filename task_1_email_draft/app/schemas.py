
from typing import Literal
from pydantic import BaseModel, Field


class DraftEmailRequest(BaseModel):
    session_id: str = Field(min_length=1)
    tone: Literal["formal", "friendly"] = "formal"


class DraftEmailResponse(BaseModel):
    subject: str
    body: str


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1)


class ChatResponse(BaseModel):
    answer: str
    sources: list[str] = []
    tool_calls: list[str] = []


class DocumentUploadResponse(BaseModel):
    filename: str
    message: str
