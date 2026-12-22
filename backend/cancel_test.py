
import asyncio
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

MCP_URL = "http://127.0.0.1:8001/mcp"

async def main():
    token = input("Enter JWT token: ").strip().strip('"')

    headers = {
        "Authorization": f"Bearer {token}"
    }

    async with httpx.AsyncClient(
        headers=headers,
        timeout=30.0
    ) as http_client:

        async with streamable_http_client(
            MCP_URL,
            http_client=http_client
        ) as (read_stream, write_stream, get_session_id):

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                print("\nCANCELLING ORDER #24")

                result = await session.call_tool(
                    "cancel_order",
                    {"order_id": 24}
                )

                for item in result.content:
                    if item.type == "text":
                        print(item.text)

                print("\nCANCEL TEST COMPLETED!")

if __name__ == "__main__":
    asyncio.run(main())
