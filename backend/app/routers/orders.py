
import secrets
import math

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db

from app.models.cart import Cart, CartItem
from app.models.order import Order
from app.models.order_item import OrderItem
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

LARGE_ORDER_LIMIT = 2000
CONFIRMATION_EXPIRY_MINUTES = 10


class PlaceOrderRequest(BaseModel):
    confirmation_id: str = Field(min_length=10)
    confirm_large_order: bool = False


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def normalize_allergens(value):

    return {
        allergen.strip().lower()
        for allergen in (value or "").split(",")
        if allergen.strip()
    }


def get_validated_cart(
    db: Session,
    current_user: User
):

    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart is empty"
        )

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == cart.restaurant_id
    ).first()

    if not restaurant or not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is closed or unavailable"
        )

    items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    if not items:
        raise HTTPException(
            status_code=400,
            detail="Cart has no items"
        )

    user_allergens = normalize_allergens(
        current_user.allergens
    )

    diet = (current_user.diet or "veg").lower()

    validated_items = []
    calculated_total = 0.0

    for item in items:

        if item.quantity is None or item.quantity <= 0:
            raise HTTPException(
                status_code=400,
                detail="Invalid cart item quantity"
            )

        dish = db.query(Dish).filter(
            Dish.id == item.dish_id,
            Dish.restaurant_id == restaurant.id
        ).first()

        if not dish or not dish.is_available:
            raise HTTPException(
                status_code=400,
                detail="A dish in your cart is unavailable"
            )

        if diet in ["veg", "jain"] and not dish.is_veg:
            raise HTTPException(
                status_code=400,
                detail=f"{dish.name} does not match your diet"
            )

        dish_allergens = normalize_allergens(
            dish.allergens
        )

        if user_allergens.intersection(dish_allergens):
            raise HTTPException(
                status_code=400,
                detail=(
                    f"{dish.name} contains an allergen "
                    "in your profile"
                )
            )

        current_price = round(float(dish.price), 2)
        cart_price = round(float(item.price), 2)

        if not math.isclose(
            current_price,
            cart_price,
            abs_tol=0.01
        ):
            raise HTTPException(
                status_code=409,
                detail=(
                    f"Price changed for {dish.name}. "
                    "Please update your cart."
                )
            )

        subtotal = round(
            current_price * item.quantity,
            2
        )

        calculated_total += subtotal

        validated_items.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "quantity": item.quantity,
            "price": current_price,
            "subtotal": subtotal
        })

    calculated_total = round(calculated_total, 2)

    return (
        cart,
        restaurant,
        items,
        validated_items,
        calculated_total
    )


def serialize_order_items(db, order_id):

    items = db.query(OrderItem).filter(
        OrderItem.order_id == order_id
    ).all()

    return [
        {
            "dish_id": item.dish_id,
            "dish_name": item.dish_name,
            "quantity": item.quantity,
            "price": item.price,
            "subtotal": item.subtotal
        }
        for item in items
    ]


def serialize_delivery_partner(order):

    if not order.delivery_boy_name and not order.delivery_boy_phone:
        return None

    return {
        "name": order.delivery_boy_name,
        "phone": order.delivery_boy_phone
    }


# --------------------------------------------------
# 1. ORDER PREVIEW
# --------------------------------------------------

@router.post("/preview")
def preview_order(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    (
        cart,
        restaurant,
        items,
        preview_items,
        total
    ) = get_validated_cart(db, current_user)

    confirmation_id = secrets.token_urlsafe(32)

    expires_at = (
        datetime.now(timezone.utc)
        + timedelta(minutes=CONFIRMATION_EXPIRY_MINUTES)
    )

    confirmation = OrderConfirmation(
        user_id=current_user.id,
        cart_id=cart.id,
        confirmation_id=confirmation_id,
        total_price=total,
        expires_at=expires_at,
        is_used=0
    )

    try:

        db.add(confirmation)
        db.commit()

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not generate order confirmation"
        )

    return {
        "message": "Order preview generated successfully",

        "restaurant": restaurant.name,

        "restaurant_id": restaurant.id,

        "items": preview_items,

        "total_price": total,

        "confirmation_id": confirmation_id,

        "expires_at": expires_at.isoformat(),

        "requires_additional_confirmation": (
            total > LARGE_ORDER_LIMIT
        ),

        "instruction": "Review your order before placing it."
    }


# --------------------------------------------------
# 2. PLACE ORDER
# --------------------------------------------------

@router.post("/place")
def place_order(
    data: PlaceOrderRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:

        confirmation = db.query(
            OrderConfirmation
        ).filter(
            OrderConfirmation.confirmation_id == data.confirmation_id,
            OrderConfirmation.user_id == current_user.id,
            OrderConfirmation.is_used == 0
        ).first()

        if not confirmation:

            raise HTTPException(
                status_code=400,
                detail="Invalid or already used confirmation ID"
            )

        now = datetime.now(timezone.utc)

        expiry = confirmation.expires_at

        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=timezone.utc)

        if expiry <= now:

            raise HTTPException(
                status_code=400,
                detail="Confirmation expired. Preview your order again."
            )

        (
            cart,
            restaurant,
            cart_items,
            validated_items,
            total
        ) = get_validated_cart(db, current_user)

        if cart.id != confirmation.cart_id:

            raise HTTPException(
                status_code=400,
                detail="Cart changed. Preview your order again."
            )

        if not math.isclose(
            total,
            float(confirmation.total_price),
            abs_tol=0.01
        ):

            raise HTTPException(
                status_code=409,
                detail="Cart total changed. Preview your order again."
            )

        if (
            total > LARGE_ORDER_LIMIT
            and not data.confirm_large_order
        ):

            raise HTTPException(
                status_code=400,
                detail=(
                    "Additional confirmation required "
                    "for orders above ₹2000"
                )
            )

        # Consume confirmation only once
        updated = db.query(
            OrderConfirmation
        ).filter(
            OrderConfirmation.id == confirmation.id,
            OrderConfirmation.is_used == 0
        ).update(
            {
                OrderConfirmation.is_used: 1
            },
            synchronize_session=False
        )

        if updated != 1:

            raise HTTPException(
                status_code=409,
                detail="Confirmation already used"
            )

        # Create order
        order = Order(
            user_id=current_user.id,
            restaurant_id=restaurant.id,
            total_price=total,
            status="PLACED",
            tracking_mode="SIMULATED"
        )

        db.add(order)

        # Generate order ID before saving items
        db.flush()

        # Save order item snapshots
        for item in validated_items:

            order_item = OrderItem(
                order_id=order.id,
                dish_id=item["dish_id"],
                dish_name=item["dish_name"],
                quantity=item["quantity"],
                price=item["price"],
                subtotal=item["subtotal"]
            )

            db.add(order_item)

        # Remove cart items
        for item in cart_items:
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
            "tracking_mode": order.tracking_mode,
            "items": validated_items
        }

    except HTTPException:

        db.rollback()
        raise

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Something went wrong while placing your order"
        )


# --------------------------------------------------
# 3. GET MY ORDERS
# --------------------------------------------------

@router.get("/")
def get_my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role == "delivery_partner":

        orders = db.query(Order).filter(
            Order.delivery_partner_user_id == current_user.id
        ).order_by(
            Order.id.desc()
        ).all()

    else:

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

            "restaurant": (
                restaurant.name if restaurant else "Restaurant"
            ),

            "restaurant_id": order.restaurant_id,

            "total_price": order.total_price,

            "status": order.status,

            "tracking_mode": (
                order.tracking_mode or "SIMULATED"
            ),

            "delivery_partner": serialize_delivery_partner(
                order
            ),

            "items": serialize_order_items(
                db,
                order.id
            )
        })

    return result


# --------------------------------------------------
# 4. TRACK ORDER
# --------------------------------------------------

@router.get("/{order_id}")
def track_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    query = db.query(Order).filter(
        Order.id == order_id
    )

    if current_user.role == "delivery_partner":

        query = query.filter(
            Order.delivery_partner_user_id == current_user.id
        )

    else:

        query = query.filter(
            Order.user_id == current_user.id
        )

    order = query.first()

    if not order:

        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == order.restaurant_id
    ).first()

    location = None

    if (
        order.delivery_latitude is not None
        and order.delivery_longitude is not None
    ):

        location = {
            "latitude": order.delivery_latitude,
            "longitude": order.delivery_longitude,

            "updated_at": (
                order.location_updated_at.isoformat()
                if order.location_updated_at else None
            )
        }

    return {

        "order_id": order.id,

        "restaurant_id": order.restaurant_id,

        "restaurant": (
            restaurant.name if restaurant else "Restaurant"
        ),

        "status": order.status,

        "total_price": order.total_price,

        "tracking_mode": (
            order.tracking_mode or "SIMULATED"
        ),

        "delivery_partner": serialize_delivery_partner(
            order
        ),

        "location": location,

        "items": serialize_order_items(
            db,
            order.id
        ),

        "all_statuses": ORDER_STATUSES
    }


# --------------------------------------------------
# 5. DELIVERY PARTNER STATUS UPDATE
# --------------------------------------------------

@router.put("/{order_id}/advance")
def advance_order_status(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "delivery_partner":

        raise HTTPException(
            status_code=403,
            detail="Only delivery partners can update order status"
        )

    order = db.query(Order).filter(
        Order.id == order_id,
        Order.delivery_partner_user_id == current_user.id
    ).first()

    if not order:

        raise HTTPException(
            status_code=404,
            detail="Assigned order not found"
        )

    if order.status not in ORDER_STATUSES:

        raise HTTPException(
            status_code=400,
            detail="Invalid current order status"
        )

    current_index = ORDER_STATUSES.index(
        order.status
    )

    if current_index == len(ORDER_STATUSES) - 1:

        return {
            "message": "Order already delivered",
            "order_id": order.id,
            "status": order.status
        }

    order.status = ORDER_STATUSES[current_index + 1]

    try:

        db.commit()
        db.refresh(order)

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not update order status"
        )

    return {
        "message": "Order status updated",
        "order_id": order.id,
        "status": order.status
    }
