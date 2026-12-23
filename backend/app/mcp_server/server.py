
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from jwt.exceptions import InvalidTokenError

from mcp.server.fastmcp import FastMCP
from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.settings import AuthSettings
from mcp.server.auth.middleware.auth_context import get_access_token

from app.config import SECRET_KEY, ALGORITHM
from app.database import SessionLocal

from app.models.user import User
from app.models.restaurant import Restaurant
from app.models.dish import Dish
from app.models.cart import Cart, CartItem
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.order_confirmation import OrderConfirmation


# ==========================================
# CONFIGURATION
# ==========================================

MCP_RESOURCE_URL = os.getenv(
    "MCP_RESOURCE_URL",
    "http://127.0.0.1:8000/mcp",
)

AUTH_ISSUER_URL = os.getenv(
    "AUTH_ISSUER_URL",
    "http://127.0.0.1:8000",
)

MCP_SCOPE = "twiggy:access"


# ==========================================
# JWT TOKEN VERIFIER
# ==========================================

class JWTTokenVerifier(TokenVerifier):

    async def verify_token(self, token: str) -> AccessToken | None:

        try:
            payload = jwt.decode(
                token,
                SECRET_KEY,
                algorithms=[ALGORITHM],
            )

            user_id = payload.get("sub")

            if user_id is None:
                return None

            expires_at = payload.get("exp")

            db = SessionLocal()

            try:
                user = db.query(User).filter(
                    User.id == int(user_id)
                ).first()

                if not user:
                    return None

            finally:
                db.close()

            return AccessToken(
                token=token,
                client_id=str(user_id),
                scopes=payload.get("scopes", [MCP_SCOPE]),
                expires_at=int(expires_at) if expires_at else None,
                resource=MCP_RESOURCE_URL,
                subject=str(user_id),
            )

        except (InvalidTokenError, ValueError, TypeError):
            return None


# ==========================================
# MCP SERVER
# ==========================================

mcp = FastMCP(
    "Twiggy Genie",

    token_verifier=JWTTokenVerifier(),

    auth=AuthSettings(
        issuer_url=AUTH_ISSUER_URL,
        resource_server_url=MCP_RESOURCE_URL,
        required_scopes=[MCP_SCOPE],
        validate_token_resource=False,
    ),

    streamable_http_path="/",
)


# ==========================================
# AUTHENTICATED USER
# ==========================================

def get_current_user(db):

    access_token = get_access_token()

    if not access_token:
        raise ValueError("Authentication required.")

    user_id = access_token.subject

    if not user_id:
        raise ValueError("Invalid user token.")

    user = db.query(User).filter(
        User.id == int(user_id)
    ).first()

    if not user:
        raise ValueError("User not found.")

    return user


# ==========================================
# ALLERGEN CHECK
# ==========================================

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

    conflicts = user_allergens.intersection(dish_allergens)

    if conflicts:
        return False, list(conflicts)

    return True, []


# ==========================================
# DIET CHECK
# ==========================================

def check_diet(user, dish):

    diet = (user.diet or "veg").lower()

    if diet in ["veg", "vegetarian"] and not dish.is_veg:
        return False

    return True


# ==========================================
# TOOL 1: SEARCH RESTAURANTS
# ==========================================

@mcp.tool()
def search_restaurants(city: str = "Chennai"):

    db = SessionLocal()

    try:

        restaurants = (
            db.query(Restaurant)
            .filter(
                Restaurant.city.ilike(f"%{city}%"),
                Restaurant.is_open == True,
            )
            .all()
        )

        if not restaurants:
            return f"No open restaurants found in {city}."

        results = []

        for restaurant in restaurants:

            results.append({
                "restaurant_id": restaurant.id,
                "name": restaurant.name,
                "city": restaurant.city,
                "address": restaurant.address,
                "cuisine": restaurant.cuisine,
                "rating": restaurant.rating,
                "delivery_time": restaurant.delivery_time,
            })

        return {
            "total": len(results),
            "restaurants": results,
        }

    except Exception as error:
        return f"Restaurant search failed: {str(error)}"

    finally:
        db.close()


# ==========================================
# TOOL 2: GET MENU
# ==========================================

@mcp.tool()
def get_menu(restaurant_id: int):

    db = SessionLocal()

    try:

        restaurant = db.query(Restaurant).filter(
            Restaurant.id == restaurant_id
        ).first()

        if not restaurant:
            return "Restaurant not found."

        dishes = db.query(Dish).filter(
            Dish.restaurant_id == restaurant_id,
            Dish.is_available == True,
        ).all()

        results = []

        for dish in dishes:

            results.append({
                "dish_id": dish.id,
                "name": dish.name,
                "description": dish.description,
                "price": dish.price,
                "category": dish.category,
                "is_veg": dish.is_veg,
                "allergens": dish.allergens,
                "preparation_time": dish.preparation_time,
            })

        return {
            "restaurant": restaurant.name,
            "total_dishes": len(results),
            "menu": results,
        }

    except Exception as error:
        return f"Menu retrieval failed: {str(error)}"

    finally:
        db.close()


# ==========================================
# TOOL 3: ADD TO CART
# ==========================================

@mcp.tool()
def add_to_cart(dish_id: int, quantity: int = 1):

    db = SessionLocal()

    try:

        if quantity <= 0:
            return "Quantity must be greater than zero."

        user = get_current_user(db)

        dish = db.query(Dish).filter(
            Dish.id == dish_id,
            Dish.is_available == True,
        ).first()

        if not dish:
            return "Dish not found or unavailable."

        allergen_ok, conflicts = check_allergens(user, dish)

        if not allergen_ok:
            return {
                "success": False,
                "message": "Allergen conflict detected.",
                "conflicts": conflicts,
            }

        if not check_diet(user, dish):
            return "This dish does not match your dietary preference."

        cart = db.query(Cart).filter(
            Cart.user_id == user.id
        ).first()

        if cart and cart.restaurant_id != dish.restaurant_id:
            return (
                "Your cart contains dishes from another restaurant. "
                "Please clear the existing cart first."
            )

        if not cart:

            cart = Cart(
                user_id=user.id,
                restaurant_id=dish.restaurant_id,
                total_price=0.0,
            )

            db.add(cart)
            db.flush()

        cart_item = db.query(CartItem).filter(
            CartItem.cart_id == cart.id,
            CartItem.dish_id == dish_id,
        ).first()

        if cart_item:

            cart_item.quantity += quantity

        else:

            cart_item = CartItem(
                cart_id=cart.id,
                dish_id=dish.id,
                quantity=quantity,
                price=dish.price,
            )

            db.add(cart_item)

        db.flush()

        items = db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).all()

        cart.total_price = sum(
            item.price * item.quantity for item in items
        )

        db.commit()

        return {
            "success": True,
            "message": f"{dish.name} added to cart.",
            "quantity": quantity,
            "cart_total": cart.total_price,
        }

    except Exception as error:

        db.rollback()
        return f"Add to cart failed: {str(error)}"

    finally:
        db.close()


# ==========================================
# TOOL 4: VIEW CART
# ==========================================

@mcp.tool()
def view_cart():

    db = SessionLocal()

    try:

        user = get_current_user(db)

        cart = db.query(Cart).filter(
            Cart.user_id == user.id
        ).first()

        if not cart:
            return "Your cart is empty."

        items = db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).all()

        if not items:
            return "Your cart is empty."

        results = []

        total = 0.0

        for item in items:

            dish = db.query(Dish).filter(
                Dish.id == item.dish_id
            ).first()

            if not dish:
                continue

            subtotal = item.price * item.quantity
            total += subtotal

            results.append({
                "dish_id": dish.id,
                "dish_name": dish.name,
                "quantity": item.quantity,
                "price": item.price,
                "subtotal": subtotal,
            })

        return {
            "cart_id": cart.id,
            "restaurant_id": cart.restaurant_id,
            "items": results,
            "total_price": total,
        }

    except Exception as error:
        return f"Cart retrieval failed: {str(error)}"

    finally:
        db.close()


# ==========================================
# TOOL 5: PREVIEW ORDER
# ==========================================

@mcp.tool()
def preview_order():

    db = SessionLocal()

    try:

        user = get_current_user(db)

        cart = db.query(Cart).filter(
            Cart.user_id == user.id
        ).first()

        if not cart:
            return "Your cart is empty."

        items = db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).all()

        if not items:
            return "Your cart is empty."

        total_price = 0.0
        order_items = []

        for item in items:

            dish = db.query(Dish).filter(
                Dish.id == item.dish_id
            ).first()

            if not dish:
                return f"Dish with ID {item.dish_id} not found."

            allergen_ok, conflicts = check_allergens(user, dish)

            if not allergen_ok:
                return {
                    "success": False,
                    "message": f"Allergen conflict in {dish.name}.",
                    "conflicts": conflicts,
                }

            if not check_diet(user, dish):
                return f"{dish.name} does not match your diet."

            subtotal = item.price * item.quantity
            total_price += subtotal

            order_items.append({
                "dish_name": dish.name,
                "quantity": item.quantity,
                "price": item.price,
                "subtotal": subtotal,
            })

        confirmation_id = secrets.token_urlsafe(24)

        confirmation = OrderConfirmation(
            user_id=user.id,
            cart_id=cart.id,
            confirmation_id=confirmation_id,
            total_price=total_price,
            expires_at=datetime.now(timezone.utc)
            + timedelta(minutes=10),
            is_used=0,
        )

        db.add(confirmation)
        db.commit()

        return {
            "success": True,
            "message": "Order preview created. Confirm before placing.",
            "confirmation_id": confirmation_id,
            "items": order_items,
            "total_price": total_price,
            "expires_in_minutes": 10,
        }

    except Exception as error:

        db.rollback()
        return f"Order preview failed: {str(error)}"

    finally:
        db.close()


# ==========================================
# TOOL 6: PLACE ORDER
# ==========================================

@mcp.tool()
def place_order(
    confirmation_id: str,
    confirm_large_order: bool = False,
):

    db = SessionLocal()

    try:

        user = get_current_user(db)

        confirmation = db.query(OrderConfirmation).filter(
            OrderConfirmation.confirmation_id == confirmation_id,
            OrderConfirmation.user_id == user.id,
        ).first()

        if not confirmation:
            return "Invalid order confirmation."

        if confirmation.is_used:
            return "This confirmation has already been used."

        now = datetime.now(timezone.utc)

        expires_at = confirmation.expires_at

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if now > expires_at:
            return "Order confirmation expired. Preview your order again."

        if confirmation.total_price > 5000 and not confirm_large_order:
            return (
                "Large order detected. "
                "Set confirm_large_order=True to confirm."
            )

        cart = db.query(Cart).filter(
            Cart.id == confirmation.cart_id,
            Cart.user_id == user.id,
        ).first()

        if not cart:
            return "Cart not found."

        cart_items = db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).all()

        if not cart_items:
            return "Your cart is empty."

        current_total = sum(
            item.price * item.quantity for item in cart_items
        )

        if abs(current_total - confirmation.total_price) > 0.01:
            return "Cart changed. Please preview your order again."

        order = Order(
            user_id=user.id,
            restaurant_id=cart.restaurant_id,
            total_price=current_total,
            status="PLACED",
            tracking_mode="SIMULATED",
        )

        db.add(order)
        db.flush()

        for item in cart_items:

            dish = db.query(Dish).filter(
                Dish.id == item.dish_id
            ).first()

            if not dish:
                db.rollback()
                return "A dish in your cart could not be found."

            order_item = OrderItem(
                order_id=order.id,
                dish_id=dish.id,
                dish_name=dish.name,
                quantity=item.quantity,
                price=item.price,
                subtotal=item.price * item.quantity,
            )

            db.add(order_item)

        confirmation.is_used = 1

        for item in cart_items:
            db.delete(item)

        cart.total_price = 0.0

        db.commit()

        return {
            "success": True,
            "message": "Order placed successfully.",
            "order_id": order.id,
            "total_price": order.total_price,
            "status": order.status,
        }

    except Exception as error:

        db.rollback()
        return f"Order placement failed: {str(error)}"

    finally:
        db.close()


# ==========================================
# TOOL 7: TRACK ORDER
# ==========================================

@mcp.tool()
def track_order(order_id: int):

    db = SessionLocal()

    try:

        user = get_current_user(db)

        order = db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user.id,
        ).first()

        if not order:
            return "Order not found."

        return {
            "order_id": order.id,
            "status": order.status,
            "total_price": order.total_price,
            "tracking_mode": order.tracking_mode,
            "delivery_boy_name": order.delivery_boy_name,
            "delivery_boy_phone": order.delivery_boy_phone,
            "delivery_latitude": order.delivery_latitude,
            "delivery_longitude": order.delivery_longitude,
            "location_updated_at": (
                order.location_updated_at.isoformat()
                if order.location_updated_at else None
            ),
        }

    except Exception as error:
        return f"Order tracking failed: {str(error)}"

    finally:
        db.close()


# ==========================================
# TOOL 8: CANCEL ORDER
# ==========================================

@mcp.tool()
def cancel_order(order_id: int):

    db = SessionLocal()

    try:

        user = get_current_user(db)

        order = db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user.id,
        ).first()

        if not order:
            return "Order not found."

        if order.status in [
            "OUT_FOR_DELIVERY",
            "DELIVERED",
            "CANCELLED",
        ]:
            return (
                f"Order cannot be cancelled. "
                f"Current status: {order.status}"
            )

        order.status = "CANCELLED"

        db.commit()

        return {
            "success": True,
            "message": "Order cancelled successfully.",
            "order_id": order.id,
            "status": order.status,
        }

    except Exception as error:

        db.rollback()
        return f"Order cancellation failed: {str(error)}"

    finally:
        db.close()
