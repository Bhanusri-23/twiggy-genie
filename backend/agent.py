
import os
import asyncio
import traceback
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

MCP_URL = "http://127.0.0.1:8001/mcp"

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found in .env file"
    )

client = genai.Client(api_key=API_KEY)


# ==========================================
# 2. MCP RESULT CONVERSION
# ==========================================

def convert_result(result):

    output = []

    for item in result.content:

        if hasattr(item, "text"):
            output.append(item.text)

        else:
            output.append(str(item))

    return {
        "result": output,
        "is_error": result.isError
    }


# ==========================================
# 3. GEMINI API WITH RETRIES
# ==========================================

def generate_gemini_response(
    contents,
    gemini_tool
):

    for attempt in range(3):

        try:

            print(
                f"\nGemini request: Attempt {attempt + 1}/3"
            )

            response = client.models.generate_content(

                model=MODEL_NAME,

                contents=contents,

                config=types.GenerateContentConfig(

                    tools=[gemini_tool],

                    system_instruction=(

                        "You are Twiggy Genie, an AI food ordering "
                        "assistant.\n"

                        "Use available MCP tools for restaurant "
                        "search, menus, carts and orders.\n"

                        "Respect the user's dietary preferences "
                        "and allergies.\n"

                        "Never recommend dishes containing "
                        "the user's allergens.\n"

                        "Never violate dietary restrictions.\n"

                        "Always use MCP tools to retrieve actual "
                        "restaurant and menu information.\n"

                        "Before placing an order, show the complete "
                        "order preview.\n"

                        "Ask for explicit user confirmation before "
                        "placing an order.\n"

                        "Never place an order without confirmation.\n"

                        "Give simple and clear responses."
                    )
                )
            )

            return response

        except Exception as error:

            print(
                f"\nGemini API attempt {attempt + 1} failed."
            )

            print("Error:", error)

            if attempt < 2:

                wait_time = (attempt + 1) * 5

                print(
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

            else:

                print(
                    "\nGemini API is temporarily unavailable."
                )

    return None


# ==========================================
# 4. MAIN AI AGENT
# ==========================================

async def main():

    print(
        "\nConnecting to Twiggy Genie MCP Server..."
    )

    try:

        async with streamable_http_client(
            MCP_URL
        ) as (
            read_stream,
            write_stream,
            get_session_id
        ):

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                print(
                    "\nMCP CONNECTION SUCCESSFUL!"
                )

                # Get available MCP tools
                mcp_tools = await session.list_tools()

                declarations = []

                print(
                    "\nAvailable MCP Tools:"
                )

                for tool in mcp_tools.tools:

                    print("-", tool.name)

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

                print(
                    f"\nTotal MCP Tools: {len(declarations)}"
                )

                print(
                    "\nTwiggy Genie AI Agent is READY!"
                )

                print(
                    "Type 'exit' to stop.\n"
                )

                # ==================================
                # CHAT LOOP
                # ==================================

                while True:

                    user_message = input(
                        "You: "
                    ).strip()

                    if user_message.lower() == "exit":

                        print(
                            "\nTwiggy Genie stopped."
                        )

                        break

                    if not user_message:
                        continue

                    contents = [user_message]

                    # Allow multiple MCP tool calls
                    for round_number in range(10):

                        # Call Gemini with retry
                        response = generate_gemini_response(
                            contents,
                            gemini_tool
                        )

                        if response is None:

                            print(
                                "\nPlease try your request again.\n"
                            )

                            break

                        if not response.candidates:

                            print(
                                "\nTwiggy Genie: No response received.\n"
                            )

                            break

                        model_content = (
                            response.candidates[0].content
                        )

                        contents.append(
                            model_content
                        )

                        function_calls = [

                            part.function_call

                            for part in model_content.parts

                            if part.function_call is not None
                        ]

                        # ==================================
                        # NORMAL TEXT RESPONSE
                        # ==================================

                        if not function_calls:

                            print(
                                "\nTwiggy Genie:",
                                response.text or "No response text.",
                                "\n"
                            )

                            break

                        # ==================================
                        # EXECUTE MCP TOOLS
                        # ==================================

                        for function_call in function_calls:

                            tool_name = function_call.name

                            arguments = dict(
                                function_call.args or {}
                            )

                            print(
                                f"\nCalling MCP tool: {tool_name}"
                            )

                            print(
                                "Arguments:",
                                arguments
                            )

                            try:

                                tool_result = await session.call_tool(

                                    tool_name,

                                    arguments=arguments
                                )

                                result_data = convert_result(
                                    tool_result
                                )

                                print(
                                    "MCP tool executed successfully."
                                )

                            except Exception as error:

                                print(
                                    "\nMCP TOOL ERROR:",
                                    error
                                )

                                result_data = {
                                    "error": str(error)
                                }

                            # Send MCP result back to Gemini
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

                    else:

                        print(
                            "\nMaximum tool-call rounds reached.\n"
                        )

    except BaseException as error:

        print(
            "\n================================"
        )

        print(
            "MCP CONNECTION FAILED!"
        )

        print(
            "================================"
        )

        traceback.print_exception(error)

        if isinstance(error, BaseExceptionGroup):

            print(
                "\nINNER ERRORS:"
            )

            for index, sub_error in enumerate(
                error.exceptions,
                start=1
            ):

                print(
                    f"\nError {index}:"
                )

                traceback.print_exception(
                    sub_error
                )


# ==========================================
# 5. START APPLICATION
# ==========================================

if __name__ == "__main__":

    asyncio.run(main())
