import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from app.database import get_order_status, get_customer_orders

load_dotenv()
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

FUNCTIONS = [
    types.FunctionDeclaration(
        name="get_order_status",
        description="Look up the status, shipping date and delivery progress for an order.",
        parameters_json_schema={
            "type": "object",
            "properties": {"order_id": {"type": "integer", "description": "The numeric order ID"}},
            "required": ["order_id"],
        },
    ),
    types.FunctionDeclaration(
        name="get_customer_orders",
        description="List orders for a customer, but only within the authenticated user's account.",
        parameters_json_schema={
            "type": "object",
            "properties": {"customer_id": {"type": "integer", "description": "The numeric customer ID"}},
            "required": ["customer_id"],
        },
    ),
]
TOOL = types.Tool(function_declarations=FUNCTIONS)


def chat_with_order_tools(message: str, logged_in_user_id: int) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing. Copy .env.example to .env and add your key.")
    client = genai.Client(api_key=api_key)
    config = types.GenerateContentConfig(
        tools=[TOOL],
        temperature=0.2,
        system_instruction=(
            "You are an order support assistant. Choose only the supplied read-only order tools. "
            "Never write, generate, or execute SQL. Never infer or disclose data not returned by a tool. "
            "If a tool says an order is not found or not owned by the user, explain that access is unavailable."
        ),
    )
    response = client.models.generate_content(model=MODEL, contents=message, config=config)
    calls = response.function_calls or []
    if not calls:
        return {"answer": response.text or "I could not generate a response.", "tool_calls": []}

    function_call_content = response.candidates[0].content
    function_response_parts = []
    executed = []
    for call in calls:
        args = dict(call.args or {})
        if call.name == "get_order_status":
            result = get_order_status(order_id=int(args["order_id"]), logged_in_user_id=logged_in_user_id)
        elif call.name == "get_customer_orders":
            result = get_customer_orders(customer_id=int(args["customer_id"]), logged_in_user_id=logged_in_user_id)
        else:
            result = {"ok": False, "error": "Unknown tool requested."}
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
