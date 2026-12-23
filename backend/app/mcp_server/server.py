
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from pydantic import AnyHttpUrl
from jwt.exceptions import InvalidTokenError

from mcp.server.fastmcp import FastMCP
from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.settings import AuthSettings
from mcp.server.auth.middleware.auth_context import get_access_token

from app.config import SECRET_KEY, ALGORITHM
from app.database import SessionLocal

from app.models.restaurant import Restaurant
from app.models.dish import Dish
from app.models.cart import Cart, CartItem
from app.models.user import User
from app.models.order import Order
from app.models.order_confirmation import OrderConfirmation


# ==================================================
# CONFIGURATION
# ==================================================

MCP_RESOURCE_URL = os.getenv(
    "MCP_RESOURCE_URL",
    "http://127.0.0.1:8000/mcp"
)

AUTH_ISSUER_URL = os.getenv(
    "AUTH_ISSUER_URL",
    "http://127.0.0.1:8000"
)

MCP_SCOPE = "twiggy:access"


# ==================================================
# JWT TOKEN VERIFICATION
# ==================================================

class JWTTokenVerifier(TokenVerifier):

    async def verify_token(self, token: str) -> AccessToken | None:

        db = SessionLocal()

        try:
            payload = jwt.decode(
                token,
                SECRET_KEY,
                algorithms=[ALGORITHM]
            )

            user_id = payload.get("sub")

            if user_id is None:
                return None

            user_id = int(user_id)

            user = db.query(User).filter(
                User.id == user_id
            ).first()

            if not user:
                return None

            return AccessToken(
                token=token,
                client_id="twiggy-genie",
                scopes=[MCP_SCOPE],
                expires_at=int(payload["exp"]),
                resource=MCP_RESOURCE_URL,
                subject=str(user.id),
                claims=payload
            )

        except (
            InvalidTokenError,
            ValueError,
            TypeError,
            KeyError
        ):
            return None

        finally:
            db.close()


# ==================================================
# AUTHENTICATED USER
# ==================================================

def get_authenticated_user_id() -> int:

    access_token = get_access_token()

    if access_token is None:
        raise PermissionError("Authentication required")

    if access_token.subject is None:
        raise PermissionError("User identity missing")

    try:
        return int(access_token.subject)

    except (ValueError, TypeError):
        raise PermissionError("Invalid user identity")


# ==================================================
# MCP SERVER CONFIGURATION
# ==================================================

mcp = FastMCP(
    "Twiggy Genie",

    instructions=(
        "AI-powered food ordering assistant. "
        "Authenticate every tool request. "
        "Always use the exact order ID supplied by the user. "
        "Never substitute another order ID. "
        "Never assume an order is delivered. "
        "Always preview an order before placing it. "
        "Never place an order without valid user confirmation."
    ),

    token_verifier=JWTTokenVerifier(),

    auth=AuthSettings(
        issuer_url=AnyHttpUrl(AUTH_ISSUER_URL),
        resource_server_url=AnyHttpUrl(MCP_RESOURCE_URL),
        required_scopes=[MCP_SCOPE],
        validate_token_resource=True
    ),

    host="0.0.0.0",
    port=8000,
    streamable_http_path="/"
)


# ==================================================
# HELPER: ALLERGEN CHECK
# ==================================================

def check_allergens(user, dish):

    user_allergens = {
        item.strip().lower()
        for item in (user.allergens or "").split(",")
        if item.strip()
    }

    dish_allergens = {
        item.strip().lower()
        for item in (dish.allergens or "").split(",")
        if item.strip()
    }

    return bool(user_allergens.intersection(dish_allergens))


# ==================================================
# HELPER: DIET CHECK
# ==================================================

def check_diet(user, dish):

    if user.diet in ["veg", "jain"] and not dish.is_veg:
        return False

    return True


# ==================================================
# 1. SEARCH RESTAURANTS
# ==================================================

@mcp.tool()
def search_restaurants(city: str = "Chennai"):

    """Search open restaurants in a city."""

    user_id = get_authenticated_user_id()

    db = SessionLocal()

    try:

        restaurants = db.query(Restaurant).filter(
            Restaurant.city.ilike(f"%{city}%"),
            Restaurant.is_open == True
        ).all()

        return [
            {
                "id": restaurant.id,
                "name": restaurant.name,
                "city": restaurant.city,
                "cuisine": restaurant.cuisine,
                "rating": restaurant.rating,
                "delivery_time": restaurant.delivery_time,
                "is_open": restaurant.is_open
            }
            for restaurant in restaurants
        ]

    finally:
        db.close()


# ==================================================
# 2. GET MENU
# ==================================================

@mcp.tool()
def get_menu(restaurant_id: int):

    """Get available dishes from a restaurant."""

    user_id = get_authenticated_user_id()

    db = SessionLocal()

    try:

        restaurant = db.query(Restaurant).filter(
            Restaurant.id == restaurant_id
        ).first()

        if not restaurant:
            return {"error": "Restaurant not found"}

        dishes = db.query(Dish).filter(
            Dish.restaurant_id == restaurant_id,
            Dish.is_available == True
        ).all()

        return [
            {
                "id": dish.id,
                "name": dish.name,
                "description": dish.description,
                "price": dish.price,
                "category": dish.category,
                "is_veg": dish.is_veg,
                "allergens": dish.allergens,
                "preparation_time": dish.preparation_time
            }
            for dish in dishes
        ]

    finally:
        db.close()


# ==================================================
# 3. ADD TO CART
# ==================================================

@mcp.tool()
def add_to_cart(dish_id: int, quantity: int = 1):

    """Add a dish to authenticated user's cart."""

    user_id = get_authenticated_user_id()

    db = SessionLocal()

    try:

        if quantity <= 0:
            return {"error": "Invalid quantity"}

        user = db.query(User).filter(
            User.id == user_id
        ).first()

        if not user:
            return {"error": "User not found"}

        dish = db.query(Dish).filter(
            Dish.id == dish_id,
            Dish.is_available == True
        ).first()

        if not dish:
            return {"error": "Dish unavailable"}

        restaurant = db.query(Restaurant).filter(
            Restaurant.id == dish.restaurant_id
        ).first()

        if not restaurant or not restaurant.is_open:
            return {"error": "Restaurant closed"}

        if not check_diet(user, dish):
            return {"error": "Diet restriction violated"}

        if check_allergens(user, dish):
            return {"error": "Allergen restriction violated"}

        cart = db.query(Cart).filter(
            Cart.user_id == user_id
        ).first()

        if cart and cart.restaurant_id != dish.restaurant_id:

            return {
                "error": "Cart contains another restaurant's items"
            }

        if not cart:

            cart = Cart(
                user_id=user_id,
                restaurant_id=dish.restaurant_id,
                total_price=0
            )

            db.add(cart)
            db.flush()

        item = db.query(CartItem).filter(
            CartItem.cart_id == cart.id,
            CartItem.dish_id == dish_id
        ).first()

        if item:
            item.quantity += quantity

        else:

            item = CartItem(
                cart_id=cart.id,
                dish_id=dish_id,
                quantity=quantity,
                price=dish.price
            )

            db.add(item)

        db.flush()

        items = db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).all()

        cart.total_price = sum(
            item.price * item.quantity
            for item in items
        )

        db.commit()

        return {
            "message": "Item added to cart successfully",
            "cart_id": cart.id,
            "dish": dish.name,
            "quantity": item.quantity,
            "total_price": cart.total_price
        }

    except Exception:

        db.rollback()
        raise

    finally:
        db.close()


# ==================================================
# 4. VIEW CART
# ==================================================

@mcp.tool()
def view_cart():

    """View authenticated user's cart."""

    user_id = get_authenticated_user_id()

    db = SessionLocal()

    try:

        cart = db.query(Cart).filter(
            Cart.user_id == user_id
        ).first()

        if not cart:
            return {"message": "Your cart is empty"}

        items = db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).all()

        result = []

        for item in items:

            dish = db.query(Dish).filter(
                Dish.id == item.dish_id
            ).first()

            if dish:

                result.append({
                    "dish_id": dish.id,
                    "dish_name": dish.name,
                    "quantity": item.quantity,
                    "price": item.price,
                    "subtotal": item.price * item.quantity
                })

        return {
            "cart_id": cart.id,
            "user_id": user_id,
            "restaurant_id": cart.restaurant_id,
            "items": result,
            "total_price": cart.total_price
        }

    finally:
        db.close()


# ==================================================
# 5. PREVIEW ORDER
# ==================================================

@mcp.tool()
def preview_order():

    """Preview order and generate confirmation token."""

    user_id = get_authenticated_user_id()

    db = SessionLocal()

    try:

        user = db.query(User).filter(
            User.id == user_id
        ).first()

        if not user:
            return {"error": "User not found"}

        cart = db.query(Cart).filter(
            Cart.user_id == user_id
        ).first()

        if not cart:
            return {"error": "Your cart is empty"}

        restaurant = db.query(Restaurant).filter(
            Restaurant.id == cart.restaurant_id
        ).first()

        if not restaurant or not restaurant.is_open:
            return {"error": "Restaurant closed"}

        items = db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).all()

        if not items:
            return {"error": "Your cart is empty"}

        order_items = []
        total = 0

        for item in items:

            dish = db.query(Dish).filter(
                Dish.id == item.dish_id
            ).first()

            if not dish or not dish.is_available:
                return {"error": "Dish unavailable"}

            if not check_diet(user, dish):
                return {"error": "Diet restriction violated"}

            if check_allergens(user, dish):
                return {"error": "Allergen restriction violated"}

            subtotal = item.price * item.quantity
            total += subtotal

            order_items.append({
                "dish_id": dish.id,
                "dish_name": dish.name,
                "quantity": item.quantity,
                "price": item.price,
                "subtotal": subtotal
            })

        confirmation_id = secrets.token_urlsafe(24)

        confirmation = OrderConfirmation(
            user_id=user_id,
            cart_id=cart.id,
            confirmation_id=confirmation_id,
            total_price=total,
            expires_at=datetime.now(timezone.utc)
            + timedelta(minutes=10),
            is_used=0
        )

        db.add(confirmation)
        db.commit()

        return {
            "message": "Order preview generated successfully",
            "restaurant": restaurant.name,
            "items": order_items,
            "total_price": total,
            "confirmation_id": confirmation_id,
            "expires_in_minutes": 10,
            "requires_additional_confirmation": total > 2000
        }

    finally:
        db.close()


# ==================================================
# 6. PLACE ORDER
# ==================================================

@mcp.tool()
def place_order(
    confirmation_id: str,
    confirm_large_order: bool = False
):

    """Place order only after valid confirmation."""

    user_id = get_authenticated_user_id()

    db = SessionLocal()

    try:

        confirmation = db.query(OrderConfirmation).filter(
            OrderConfirmation.confirmation_id == confirmation_id,
            OrderConfirmation.user_id == user_id
        ).first()

        if not confirmation:
            return {"error": "Invalid confirmation ID"}

        if confirmation.is_used:
            return {"error": "Confirmation already used"}

        expires_at = confirmation.expires_at

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if datetime.now(timezone.utc) > expires_at:
            return {"error": "Confirmation expired"}

        if confirmation.total_price > 2000 and not confirm_large_order:

            return {
                "error": "Additional confirmation required"
            }

        cart = db.query(Cart).filter(
            Cart.id == confirmation.cart_id,
            Cart.user_id == user_id
        ).first()

        if not cart:
            return {"error": "Cart not found"}

        restaurant = db.query(Restaurant).filter(
            Restaurant.id == cart.restaurant_id
        ).first()

        if not restaurant or not restaurant.is_open:
            return {"error": "Restaurant closed"}

        items = db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).all()

        if not items:
            return {"error": "Cart is empty"}

        user = db.query(User).filter(
            User.id == user_id
        ).first()

        if not user:
            return {"error": "User not found"}

        total = 0

        for item in items:

            dish = db.query(Dish).filter(
                Dish.id == item.dish_id
            ).first()

            if not dish or not dish.is_available:
                return {"error": "Dish unavailable"}

            if not check_diet(user, dish):
                return {"error": "Diet restriction violated"}

            if check_allergens(user, dish):
                return {"error": "Allergen restriction violated"}

            total += item.price * item.quantity

        if abs(total - confirmation.total_price) > 0.01:
            return {"error": "Cart changed. Preview again."}

        order = Order(
            user_id=user_id,
            restaurant_id=cart.restaurant_id,
            total_price=total,
            status="PLACED"
        )

        db.add(order)
        db.flush()

        confirmation.is_used = 1

        db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).delete(synchronize_session=False)

        db.delete(cart)

        db.commit()
        db.refresh(order)

        return {
            "message": "Order placed successfully",
            "order_id": order.id,
            "restaurant": restaurant.name,
            "total_price": total,
            "status": order.status
        }

    except Exception:

        db.rollback()
        raise

    finally:
        db.close()


# ==================================================
# 7. TRACK ORDER
# ==================================================

@mcp.tool()
def track_order(order_id: int):

    """Track exact order belonging to authenticated user."""

    user_id = get_authenticated_user_id()

    db = SessionLocal()

    try:

        order = db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user_id
        ).first()

        if not order:

            return {
                "success": False,
                "error": f"Order #{order_id} not found for this user.",
                "requested_order_id": order_id
            }

        restaurant = db.query(Restaurant).filter(
            Restaurant.id == order.restaurant_id
        ).first()

        return {
            "success": True,
            "message": "Order tracking successful",
            "requested_order_id": order_id,
            "order_id": order.id,
            "restaurant": (
                restaurant.name if restaurant else "Unknown"
            ),
            "total_price": order.total_price,
            "status": order.status,
            "tracking_mode": "SIMULATED",
            "delivery_partner": "Not assigned"
        }

    finally:
        db.close()


# ==================================================
# 8. CANCEL ORDER
# ==================================================

@mcp.tool()
def cancel_order(order_id: int):

    """Cancel eligible order belonging to authenticated user."""

    user_id = get_authenticated_user_id()

    db = SessionLocal()

    try:

        order = db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user_id
        ).first()

        if not order:

            return {
                "error": "Order not found for this user"
            }

        if order.status == "CANCELLED":

            return {
                "message": "Order already cancelled",
                "order_id": order.id,
                "status": order.status
            }

        if order.status in [
            "OUT_FOR_DELIVERY",
            "DELIVERED"
        ]:

            return {
                "error": "Order cannot be cancelled at this stage"
            }

        order.status = "CANCELLED"

        db.commit()
        db.refresh(order)

        return {
            "message": "Order cancelled successfully",
            "order_id": order.id,
            "status": order.status
        }

    except Exception:

        db.rollback()
        raise

    finally:
        db.close()


# ==================================================
# STANDALONE SERVER START
# ==================================================

if __name__ == "__main__":

    print("Starting Twiggy Genie MCP Server...")
    print(f"MCP URL: {MCP_RESOURCE_URL}")

    mcp.run(transport="streamable-http")
