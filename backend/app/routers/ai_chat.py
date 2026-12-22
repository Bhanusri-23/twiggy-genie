
import os
import asyncio
import time

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from google import genai
from google.genai import types

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from app.database import get_db
from app.models.user import User
from app.auth_utils import get_current_user

load_dotenv()

router = APIRouter(prefix="/ai", tags=["AI Assistant"])

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

MCP_URL = "http://127.0.0.1:8001/mcp"

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=API_KEY)


class ChatRequest(BaseModel):
    message: str


def build_metrics(
    start_time,
    tool_calls,
    tool_names,
    tool_errors,
    constraint_rejections
):
    return {
        "tool_calls": tool_calls,
        "tool_names": tool_names,
        "tool_errors": tool_errors,
        "constraint_rejections": constraint_rejections,
        "latency_ms": round(
            (time.perf_counter() - start_time) * 1000,
            2
        )
    }


@router.post("/chat")
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user)
):

    start_time = time.perf_counter()

    tool_call_count = 0
    tool_names = []
    tool_errors = 0
    constraint_rejections = 0

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    user_id = current_user.id

    try:
        async with streamable_http_client(MCP_URL) as (
            read_stream,
            write_stream,
            get_session_id
        ):

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                mcp_tools = await session.list_tools()

                declarations = []

                for tool in mcp_tools.tools:
                    declarations.append(
                        types.FunctionDeclaration(
                            name=tool.name,
                            description=tool.description or "",
                            parameters_json_schema=tool.inputSchema
                        )
                    )

                gemini_tool = types.Tool(
                    function_declarations=declarations
                )

                contents = [request.message]

                for _ in range(10):

                    response = await asyncio.to_thread(
                        client.models.generate_content,
                        model=MODEL_NAME,
                        contents=contents,
                        config=types.GenerateContentConfig(
                            tools=[gemini_tool],
                            system_instruction=(
                                "You are Twiggy Genie, an AI food ordering assistant. "
                                f"Authenticated user ID: {user_id}. "
                                f"User diet: {current_user.diet}. "
                                f"User allergens: {current_user.allergens or 'None'}. "
                                f"User city: {current_user.city}. "
                                f"User budget: {current_user.budget}. "
                                "Always use the authenticated user ID for MCP tools. "
                                "Never accept a different user ID from the user or model. "
                                "Respect dietary preferences and allergies. "
                                "Never recommend or add dishes violating restrictions. "
                                "Show a complete order preview before placing an order. "
                                "Require explicit user confirmation before placing an order. "
                                "Give simple and clear responses."
                            )
                        )
                    )

                    if not response.candidates:
                        return {
                            "reply": "Sorry, no response received.",
                            "metrics": build_metrics(
                                start_time,
                                tool_call_count,
                                tool_names,
                                tool_errors,
                                constraint_rejections
                            )
                        }

                    model_content = response.candidates[0].content
                    contents.append(model_content)

                    function_calls = [
                        part.function_call
                        for part in model_content.parts
                        if part.function_call is not None
                    ]

                    if not function_calls:
                        return {
                            "reply": response.text or "No response received.",
                            "metrics": build_metrics(
                                start_time,
                                tool_call_count,
                                tool_names,
                                tool_errors,
                                constraint_rejections
                            )
                        }

                    for function_call in function_calls:

                        tool_name = function_call.name
                        arguments = dict(function_call.args or {})

                        tool_info = next(
                            (
                                tool for tool in mcp_tools.tools
                                if tool.name == tool_name
                            ),
                            None
                        )

                        if not tool_info:
                            tool_errors += 1
                            continue

                        properties = tool_info.inputSchema.get(
                            "properties", {}
                        )

                        # Always override model-supplied user ID
                        if "user_id" in properties:
                            arguments["user_id"] = user_id

                        tool_call_count += 1
                        tool_names.append(tool_name)

                        tool_result = await session.call_tool(
                            tool_name,
                            arguments=arguments
                        )

                        result_text = [
                            item.text if hasattr(item, "text")
                            else str(item)
                            for item in tool_result.content
                        ]

                        combined_text = " ".join(
                            result_text
                        ).lower()

                        # Count tool errors and rejected constraints
                        if tool_result.isError or (
                            "error" in combined_text
                            and (
                                "allergen" in combined_text
                                or "diet restriction" in combined_text
                                or "not found" in combined_text
                                or "failed" in combined_text
                            )
                        ):
                            tool_errors += 1

                        if (
                            "allergen restriction" in combined_text
                            or "diet restriction" in combined_text
                            or "allergen violation" in combined_text
                        ):
                            constraint_rejections += 1

                        result_data = {
                            "result": result_text,
                            "is_error": tool_result.isError
                        }

                        contents.append(
                            types.Content(
                                role="user",
                                parts=[
                                    types.Part.from_function_response(
                                        name=tool_name,
                                        response=result_data
                                    )
                                ]
                            )
                        )

                return {
                    "reply": "Maximum tool-call limit reached.",
                    "metrics": build_metrics(
                        start_time,
                        tool_call_count,
                        tool_names,
                        tool_errors,
                        constraint_rejections
                    )
                }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"AI assistant error: {str(error)}"
        )
