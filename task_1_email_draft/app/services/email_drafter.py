import json
from google import genai
from google.genai import types

from app.config import GEMINI_API_KEY, GEMINI_MODEL
from app.schemas import DraftEmailResponse


def generate_email(conversation: list[dict], tone: str) -> DraftEmailResponse:
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured")

    if not conversation:
        raise ValueError("Conversation history is empty")

    conversation_text = "\n".join(
        f"{item.get('role', 'unknown')}: {item.get('content', '')}"
        for item in conversation
    )

    prompt = f"""
Create a polite summary email from the conversation below.

Tone: {tone}
Include an appropriate subject and an email body that identifies the recipient
when known, summarizes key points, and states reasonable next steps.
Do not invent names, facts, promises, dates, or actions.
If the recipient is unknown, use a neutral greeting.
Return only the requested structured output.

Conversation:
{conversation_text}
"""

    client = genai.Client(api_key=GEMINI_API_KEY)
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=DraftEmailResponse,
        ),
    )

    data = json.loads(response.text)
    return DraftEmailResponse.model_validate(data)
