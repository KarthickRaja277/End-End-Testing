
import io

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from google import genai

from pypdf import PdfReader
from docx import Document

from app.config import GEMINI_API_KEY, GEMINI_MODEL
from app.schemas import (
    DraftEmailRequest,
    DraftEmailResponse,
    ChatRequest,
    ChatResponse,
    DocumentUploadResponse,
)
from app.services.email_drafter import generate_email


app = FastAPI(title="Task 1 and Task 2 API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Existing conversations for Task 1 testing
conversation_history: dict[str, list[dict]] = {
    "order123": [
        {"role": "user", "content": "Hi, I am Rahul."},
        {"role": "user", "content": "My order has not arrived."},
        {"role": "assistant", "content": "Please share your order ID."},
        {"role": "user", "content": "My order ID is ORD101."},
        {"role": "assistant", "content": "We will review the delivery status."}
    ],
    "refund123": [
        {"role": "user", "content": "Hello, I am Priya."},
        {"role": "user", "content": "I want to request a refund."},
        {"role": "assistant", "content": "Can you provide the reason?"},
        {"role": "user", "content": "The product arrived damaged."},
        {"role": "assistant", "content": "We can review your refund request."}
    ]
}

# Uploaded document text is kept in memory while the server is running
uploaded_documents: list[dict] = []


@app.get("/")
def home():
    return {"message": "Task 1 and Task 2 API is running"}


# TASK 2: Document upload
@app.post("/documents", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):

    filename = file.filename or ""
    extension = filename.lower().rsplit(".", 1)[-1]

    if extension not in ["pdf", "docx"]:
        raise HTTPException(
            status_code=415,
            detail="Only PDF and DOCX files are supported"
        )

    content = await file.read()

    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    try:
        if extension == "pdf":
            reader = PdfReader(io.BytesIO(content))
            extracted_text = "\n".join(
                page.extract_text() or "" for page in reader.pages
            )

        else:
            document = Document(io.BytesIO(content))
            extracted_text = "\n".join(
                paragraph.text for paragraph in document.paragraphs
            )

        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in the document"
            )

        uploaded_documents.append({
            "filename": filename,
            "content": extracted_text
        })

        return {
            "filename": filename,
            "message": "Document uploaded and processed successfully"
        }

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Document processing failed: {str(exc)}"
        )


# TASK 2: Chat endpoint
@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    if not GEMINI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="GEMINI_API_KEY is not configured"
        )

    history = conversation_history.setdefault(
        request.session_id, []
    )

    history.append({
        "role": "user",
        "content": request.message
    })

    document_context = "\n\n".join(
        f"Document: {doc['filename']}\n{doc['content']}"
        for doc in uploaded_documents
    )

    conversation_context = "\n".join(
        f"{item['role']}: {item['content']}"
        for item in history[-10:]
    )

    prompt = f"""
You are a helpful AI assistant.

Answer the user's question using the uploaded documents
when they are relevant.

Use only facts explicitly supported by the uploaded documents.
If the documents do not contain enough evidence to answer, reply exactly:
"I don't know based on the uploaded documents."
Do not use general knowledge to fill gaps. Do not invent facts.

UPLOADED DOCUMENTS:
{document_context if document_context else "No documents uploaded."}

CONVERSATION:
{conversation_context}

Provide a helpful answer.
"""

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        answer = response.text or "I could not generate an answer."

        history.append({
            "role": "assistant",
            "content": answer
        })

        sources = [
            doc["filename"] for doc in uploaded_documents
        ]

        return ChatResponse(
            answer=answer,
            sources=sources,
            tool_calls=[
                "Document retrieval: uploaded document text included in context",
                "Conversation history retrieval: latest 10 messages"
            ]
        )

    except Exception as exc:
        # Remove the unanswered user message if generation failed
        history.pop()

        raise HTTPException(
            status_code=502,
            detail=f"AI service failed: {str(exc)}"
        )


# TASK 1: Email draft endpoint
@app.post("/draft-email", response_model=DraftEmailResponse)
def draft_email(request: DraftEmailRequest):

    history = conversation_history.get(request.session_id, [])

    if not history:
        raise HTTPException(
            status_code=404,
            detail="No conversation found for this session"
        )

    try:
        draft = generate_email(history[-5:], request.tone)
        return draft

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Email draft generation failed: {str(exc)}"
        )
