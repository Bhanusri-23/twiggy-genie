
import asyncio
import json
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


MCP_URL = "http://127.0.0.1:8001/mcp"


def get_json_result(result):
    for item in result.content:
        if item.type == "text":
            try:
                return json.loads(item.text)
            except json.JSONDecodeError:
                print(item.text)

    return {}


async def main():
    token = input("Enter JWT token: ").strip().strip('"')

    if not token:
        print("JWT token is required!")
        return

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

                print("\n==============================")
                print("TWIGGY GENIE MCP TEST")
                print("==============================")

                tools = await session.list_tools()
                print("\nTotal tools available:", len(tools.tools))

                # 1. Restaurant Search
                print("\n1. RESTAURANT SEARCH")

                result = await session.call_tool(
                    "search_restaurants",
                    {"city": "Chennai"}
                )
                print(result)

                # 2. Restaurant Menu
                print("\n2. RESTAURANT MENU")

                result = await session.call_tool(
                    "get_menu",
                    {"restaurant_id": 1}
                )
                print(result)

                # 3. Add to Cart
                print("\n3. ADD TO CART")

                result = await session.call_tool(
                    "add_to_cart",
                    {
                        "dish_id": 6,
                        "quantity": 1
                    }
                )
                print(result)

                # 4. View Cart
                print("\n4. VIEW CART")

                result = await session.call_tool(
                    "view_cart",
                    {}
                )
                print(result)

                # 5. Preview Order
                print("\n5. PREVIEW ORDER")

                preview_result = await session.call_tool(
                    "preview_order",
                    {}
                )
                print(preview_result)

                preview_data = get_json_result(preview_result)
                confirmation_id = preview_data.get("confirmation_id")

                if not confirmation_id:
                    print("\nCould not get confirmation ID.")
                    print("Order placement skipped.")
                    return

                # 6. Place Order
                print("\n6. PLACE ORDER")

                order_result = await session.call_tool(
                    "place_order",
                    {
                        "confirmation_id": confirmation_id,
                        "confirm_large_order": False
                    }
                )

                print(order_result)

                order_data = get_json_result(order_result)

                if order_result.isError:
                    print("\nOrder placement failed.")
                    return

                order_id = order_data.get("order_id")

                if order_id is None:
                    print("\nOrder ID not found in response.")
                    print("Please check the place order output.")
                    return

                # 7. Track Order
                print("\n7. TRACK ORDER")

                tracking_result = await session.call_tool(
                    "track_order",
                    {"order_id": order_id}
                )

                print(tracking_result)

                print("\n==============================")
                print("MCP TEST COMPLETED")
                print("==============================")


if __name__ == "__main__":
    asyncio.run(main())
