
import asyncio
import json

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from app.database import SessionLocal
from app.models.cart import Cart, CartItem


USER_ID = 1
RESTAURANT_ID = 2
PANEER_DISH_ID = 1


def read_json(result):
    for content in result.content:
        if hasattr(content, "text"):
            try:
                return json.loads(content.text)
            except json.JSONDecodeError:
                continue
    return {}


def clear_test_cart():
    """Clear old test items before starting a fresh test."""
    db = SessionLocal()

    try:
        carts = db.query(Cart).filter(
            Cart.user_id == USER_ID
        ).all()

        for cart in carts:
            db.query(CartItem).filter(
                CartItem.cart_id == cart.id
            ).delete(synchronize_session=False)

            db.delete(cart)

        db.commit()
        print("Old test cart cleared successfully!")

    finally:
        db.close()


async def main():

    print("Connecting to Twiggy Genie...")

    clear_test_cart()

    async with streamable_http_client(
        "http://127.0.0.1:8001/mcp"
    ) as (read_stream, write_stream, get_session_id):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            print("\nMCP CONNECTION SUCCESSFUL!")

            # 1. List tools
            tools = await session.list_tools()

            expected = [
                "search_restaurants",
                "get_menu",
                "add_to_cart",
                "view_cart",
                "preview_order",
                "place_order",
                "track_order",
                "cancel_order"
            ]

            actual = [tool.name for tool in tools.tools]

            print("\nAvailable MCP Tools:")

            for name in actual:
                print("-", name)

            print("\nTotal Tools:", len(actual))

            missing = [
                name for name in expected
                if name not in actual
            ]

            if missing:
                print("Missing tools:", missing)
                return

            # 2. Search restaurants
            print("\n1. Testing Search Restaurants...")

            result = await session.call_tool(
                "search_restaurants",
                arguments={"city": "Chennai"}
            )

            print(result.content)

            if result.isError:
                print("Restaurant search failed!")
                return

            # 3. Get menu
            print("\n2. Testing Get Menu...")

            result = await session.call_tool(
                "get_menu",
                arguments={
                    "restaurant_id": RESTAURANT_ID
                }
            )

            print(result.content)

            if result.isError:
                print("Menu test failed!")
                return

            # 4. Add vegetarian Paneer
            print("\n3. Testing Add To Cart...")

            result = await session.call_tool(
                "add_to_cart",
                arguments={
                    "user_id": USER_ID,
                    "dish_id": PANEER_DISH_ID,
                    "quantity": 1
                }
            )

            print(result.content)

            data = read_json(result)

            if result.isError or "error" in data:
                print("Add to cart failed:", data)
                return

            # 5. View cart
            print("\n4. Testing View Cart...")

            result = await session.call_tool(
                "view_cart",
                arguments={"user_id": USER_ID}
            )

            print(result.content)

            cart_data = read_json(result)

            if result.isError or "error" in cart_data:
                print("View cart failed!")
                return

            # 6. Preview order
            print("\n5. Testing Preview Order...")

            result = await session.call_tool(
                "preview_order",
                arguments={"user_id": USER_ID}
            )

            print(result.content)

            preview = read_json(result)

            if result.isError or "error" in preview:
                print("Preview failed:", preview)
                return

            confirmation_id = preview.get("confirmation_id")

            if not confirmation_id:
                print("Confirmation ID missing!")
                return

            print("\nOrder preview successful!")

            # 7. Place order
            print("\n6. Testing Place Order...")

            result = await session.call_tool(
                "place_order",
                arguments={
                    "user_id": USER_ID,
                    "confirmation_id": confirmation_id
                }
            )

            print(result.content)

            order_data = read_json(result)

            if result.isError or "error" in order_data:
                print("Place order failed:", order_data)
                return

            order_id = order_data.get("order_id")

            if not order_id:
                print("Order ID missing!")
                return

            print("\nNew Order ID:", order_id)

            # 8. Track order
            print("\n7. Testing Track Order...")

            result = await session.call_tool(
                "track_order",
                arguments={
                    "user_id": USER_ID,
                    "order_id": order_id
                }
            )

            print(result.content)

            tracking = read_json(result)

            if result.isError or "error" in tracking:
                print("Tracking failed:", tracking)
                return

            # 9. Cancel order
            print("\n8. Testing Cancel Order...")

            result = await session.call_tool(
                "cancel_order",
                arguments={
                    "user_id": USER_ID,
                    "order_id": order_id
                }
            )

            print(result.content)

            cancellation = read_json(result)

            if result.isError or "error" in cancellation:
                print("Cancellation failed:", cancellation)
                return

            print("\n================================")
            print("ALL 8 MCP TOOLS TEST COMPLETED!")
            print("================================")


if __name__ == "__main__":
    asyncio.run(main())
