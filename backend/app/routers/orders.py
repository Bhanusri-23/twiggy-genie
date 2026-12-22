
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.cart import Cart, CartItem
from app.models.order import Order
from app.models.restaurant import Restaurant
from app.models.dish import Dish
from app.models.user import User
from app.models.order_confirmation import OrderConfirmation
from app.auth_utils import get_current_user


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


ORDER_STATUSES = [
    "PLACED",
    "ACCEPTED",
    "PREPARING",
    "OUT_FOR_DELIVERY",
    "DELIVERED"
]


class PlaceOrderRequest(BaseModel):
    confirmation_id: str
    confirm_large_order: bool = False


# --------------------------------
# 1. PREVIEW ORDER
# --------------------------------

@router.post("/preview")
def preview_order(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if not cart:
        raise HTTPException(404, "Cart is empty")

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == cart.restaurant_id
    ).first()

    if not restaurant or not restaurant.is_open:
        raise HTTPException(
            400,
            "Restaurant is closed or unavailable"
        )

    items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    if not items:
        raise HTTPException(400, "Cart has no items")

    preview_items = []

    user_allergens = {
        a.strip().lower()
        for a in (current_user.allergens or "").replace(";", ",").split(",")
        if a.strip()
    }

    for item in items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if not dish or not dish.is_available:
            raise HTTPException(
                400,
                "A dish in your cart is unavailable"
            )

        if current_user.diet in ["veg", "jain"] and not dish.is_veg:
            raise HTTPException(
                400,
                f"{dish.name} does not match your diet"
            )

        dish_allergens = {
            a.strip().lower()
            for a in (dish.allergens or "").replace(";", ",").split(",")
            if a.strip()
        }

        if user_allergens.intersection(dish_allergens):
            raise HTTPException(
                400,
                f"{dish.name} contains an allergen in your profile"
            )

        preview_items.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "quantity": item.quantity,
            "price": item.price,
            "subtotal": item.price * item.quantity
        })

    confirmation_id = secrets.token_urlsafe(24)

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)

    confirmation = OrderConfirmation(
        user_id=current_user.id,
        cart_id=cart.id,
        confirmation_id=confirmation_id,
        total_price=cart.total_price,
        expires_at=expires_at,
        is_used=0
    )

    db.add(confirmation)
    db.commit()

    return {
        "message": "Order preview generated successfully",
        "restaurant": restaurant.name,
        "items": preview_items,
        "total_price": cart.total_price,
        "confirmation_id": confirmation_id,
        "expires_at": expires_at.isoformat(),
        "requires_additional_confirmation": cart.total_price > 2000,
        "instruction": "Explicit confirmation is required before placing your order."
    }


# --------------------------------
# 2. PLACE ORDER
# --------------------------------

@router.post("/place")
def place_order(
    data: PlaceOrderRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    confirmation = db.query(OrderConfirmation).filter(
        OrderConfirmation.confirmation_id == data.confirmation_id,
        OrderConfirmation.user_id == current_user.id,
        OrderConfirmation.is_used == 0
    ).first()

    if not confirmation:
        raise HTTPException(
            400,
            "Invalid or already used confirmation ID"
        )

    now = datetime.now(timezone.utc)
    expiry = confirmation.expires_at

    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)

    if expiry <= now:
        raise HTTPException(
            400,
            "Confirmation expired. Preview your order again."
        )

    cart = db.query(Cart).filter(
        Cart.id == confirmation.cart_id,
        Cart.user_id == current_user.id
    ).first()

    if not cart:
        raise HTTPException(
            400,
            "Cart not found. Preview your order again."
        )

    if cart.total_price != confirmation.total_price:
        raise HTTPException(
            400,
            "Cart has changed. Preview your order again."
        )

    if cart.total_price > 2000 and not data.confirm_large_order:
        raise HTTPException(
            400,
            "Additional confirmation required for orders above ₹2000"
        )

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == cart.restaurant_id
    ).first()

    if not restaurant or not restaurant.is_open:
        raise HTTPException(400, "Restaurant is closed")

    items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    if not items:
        raise HTTPException(400, "Cart is empty")

    user_allergens = {
        a.strip().lower()
        for a in (current_user.allergens or "").replace(";", ",").split(",")
        if a.strip()
    }

    for item in items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if not dish or not dish.is_available:
            raise HTTPException(
                400,
                "A dish in your cart is unavailable"
            )

        if current_user.diet in ["veg", "jain"] and not dish.is_veg:
            raise HTTPException(
                400,
                f"{dish.name} does not match your diet"
            )

        dish_allergens = {
            a.strip().lower()
            for a in (dish.allergens or "").replace(";", ",").split(",")
            if a.strip()
        }

        if user_allergens.intersection(dish_allergens):
            raise HTTPException(
                400,
                f"{dish.name} contains an allergen in your profile"
            )

    order = Order(
        user_id=current_user.id,
        restaurant_id=cart.restaurant_id,
        total_price=cart.total_price,
        status="PLACED",
        delivery_boy_name="Rahul Kumar",
        delivery_boy_phone="9876543210",
        delivery_latitude=13.0827,
        delivery_longitude=80.2707,
        tracking_mode="SIMULATED"
    )

    db.add(order)

    confirmation.is_used = 1

    for item in items:
        db.delete(item)

    db.delete(cart)

    db.commit()
    db.refresh(order)

    return {
        "message": "Order placed successfully",
        "order_id": order.id,
        "restaurant": restaurant.name,
        "total_price": order.total_price,
        "status": order.status,
        "delivery_partner": {
            "name": order.delivery_boy_name,
            "phone": order.delivery_boy_phone
        },
        "tracking_mode": order.tracking_mode
    }


# --------------------------------
# 3. GET MY ORDERS
# --------------------------------

@router.get("/")
def get_my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    orders = db.query(Order).filter(
        Order.user_id == current_user.id
    ).order_by(
        Order.id.desc()
    ).all()

    result = []

    for order in orders:
        restaurant = db.query(Restaurant).filter(
            Restaurant.id == order.restaurant_id
        ).first()

        result.append({
            "order_id": order.id,
            "restaurant_id": order.restaurant_id,
            "restaurant": restaurant.name if restaurant else "Restaurant",
            "total_price": order.total_price,
            "status": order.status,
            "delivery_partner": {
                "name": order.delivery_boy_name,
                "phone": order.delivery_boy_phone
            },
            "tracking_mode": order.tracking_mode
        })

    return result


# --------------------------------
# 4. TRACK ORDER
# --------------------------------

@router.get("/{order_id}")
def track_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(404, "Order not found")

    return {
        "order_id": order.id,
        "restaurant_id": order.restaurant_id,
        "status": order.status,
        "total_price": order.total_price,
        "delivery_partner": {
            "name": order.delivery_boy_name,
            "phone": order.delivery_boy_phone
        },
        "location": {
            "latitude": order.delivery_latitude,
            "longitude": order.delivery_longitude
        },
        "tracking_mode": order.tracking_mode,
        "all_statuses": ORDER_STATUSES
    }


# --------------------------------
# 5. ADVANCE DELIVERY STATUS
# --------------------------------

@router.put("/{order_id}/advance")
def advance_order_status(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(404, "Order not found")

    if order.status not in ORDER_STATUSES:
        raise HTTPException(400, "Invalid order status")

    current_index = ORDER_STATUSES.index(order.status)

    if current_index == len(ORDER_STATUSES) - 1:
        return {
            "message": "Order already delivered",
            "order_id": order.id,
            "status": order.status
        }

    order.status = ORDER_STATUSES[current_index + 1]

    demo_locations = {
        "PLACED": (13.0827, 80.2707),
        "ACCEPTED": (13.0810, 80.2680),
        "PREPARING": (13.0780, 80.2650),
        "OUT_FOR_DELIVERY": (13.0750, 80.2600),
        "DELIVERED": (13.0670, 80.2500)
    }

    latitude, longitude = demo_locations[order.status]

    order.delivery_latitude = latitude
    order.delivery_longitude = longitude

    db.commit()
    db.refresh(order)

    return {
        "message": "Delivery tracking updated",
        "order_id": order.id,
        "status": order.status,
        "delivery_partner": {
            "name": order.delivery_boy_name,
            "phone": order.delivery_boy_phone
        },
        "location": {
            "latitude": order.delivery_latitude,
            "longitude": order.delivery_longitude
        },
        "tracking_mode": order.tracking_mode
    }
