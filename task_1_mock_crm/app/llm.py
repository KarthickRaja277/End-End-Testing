import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from app.crm_tool import get_customer_details

load_dotenv()
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

DECLARATION = types.FunctionDeclaration(
    name="get_customer_details",
    description="Look up a customer in the CRM when the user asks about a customer's plan or profile details.",
    parameters_json_schema={
        "type": "object",
        "properties": {"customer_id": {"type": "integer", "description": "The numeric customer ID"}},
        "required": ["customer_id"],
    },
)
TOOLS = types.Tool(function_declarations=[DECLARATION])


def chat_with_tools(message: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing. Copy .env.example to .env and add your key.")
    client = genai.Client(api_key=api_key)
    config = types.GenerateContentConfig(
        tools=[TOOLS],
        system_instruction=(
            "You are a helpful CRM assistant. Use get_customer_details for questions about a customer's "
            "plan or profile. Never invent CRM data. If the tool reports an error, explain it clearly."
        ),
        temperature=0.2,
    )
    response = client.models.generate_content(model=MODEL, contents=message, config=config)
    calls = response.function_calls or []
    if not calls:
        return {"answer": response.text or "I could not generate a response.", "tool_calls": []}

    function_call_content = response.candidates[0].content
    function_response_parts = []
    executed = []
    for call in calls:
        if call.name != "get_customer_details":
            result = {"ok": False, "error": "Unknown tool requested."}
        else:
            args = dict(call.args or {})
            result = get_customer_details(**args)
            executed.append({"tool": call.name, "arguments": args})
        function_response_parts.append(
            types.Part.from_function_response(name=call.name, response={"result": result})
        )
    final_response = client.models.generate_content(
        model=MODEL,
        contents=[
            types.Content(role="user", parts=[types.Part.from_text(text=message)]),
            function_call_content,
            types.Content(role="tool", parts=function_response_parts),
        ],
        config=config,
    )
    return {"answer": final_response.text or "I could not generate a response.", "tool_calls": executed}
