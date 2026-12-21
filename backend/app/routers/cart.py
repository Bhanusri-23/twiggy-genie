
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.database import get_db
from app.models.cart import Cart, CartItem
from app.models.dish import Dish
from app.models.restaurant import Restaurant
from app.models.user import User
from app.auth_utils import get_current_user

router = APIRouter(
    prefix="/cart",
    tags=["Cart"]
)


class AddToCart(BaseModel):
    restaurant_id: int
    dish_id: int
    quantity: int = Field(default=1, gt=0)


def check_diet_and_allergens(user: User, dish: Dish):

    diet = (user.diet or "veg").strip().lower()

    if diet in ["veg", "jain"] and not dish.is_veg:
        raise HTTPException(
            status_code=403,
            detail=f"{diet.capitalize()} users cannot add non-vegetarian dishes"
        )

    if diet == "eggetarian" and not dish.is_veg:
        raise HTTPException(
            status_code=403,
            detail="Egg and meat types are not separately identified"
        )

    if diet not in ["veg", "jain", "eggetarian", "nonveg"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid diet preference"
        )

    user_allergens = {
        a.strip().lower()
        for a in (user.allergens or "").replace(";", ",").split(",")
        if a.strip()
    }

    dish_allergens = {
        a.strip().lower()
        for a in (dish.allergens or "").replace(";", ",").split(",")
        if a.strip()
    }

    matched = user_allergens.intersection(dish_allergens)

    if matched:
        raise HTTPException(
            status_code=403,
            detail=f"Dish contains your allergen(s): {', '.join(sorted(matched))}"
        )


# ADD TO CART
@router.post("/add")
def add_to_cart(
    data: AddToCart,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == data.restaurant_id
    ).first()

    if not restaurant or not restaurant.is_open:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found or closed"
        )

    dish = db.query(Dish).filter(
        Dish.id == data.dish_id,
        Dish.restaurant_id == data.restaurant_id,
        Dish.is_available == True
    ).first()

    if not dish:
        raise HTTPException(
            status_code=404,
            detail="Dish not found or unavailable"
        )

    check_diet_and_allergens(current_user, dish)

    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if cart and cart.restaurant_id != data.restaurant_id:
        raise HTTPException(
            status_code=400,
            detail="Clear your existing cart before choosing another restaurant"
        )

    if not cart:
        cart = Cart(
            user_id=current_user.id,
            restaurant_id=data.restaurant_id,
            total_price=0
        )
        db.add(cart)
        db.flush()

    item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.dish_id == data.dish_id
    ).first()

    if item:
        item.quantity += data.quantity
    else:
        item = CartItem(
            cart_id=cart.id,
            dish_id=dish.id,
            quantity=data.quantity,
            price=dish.price
        )
        db.add(item)

    db.flush()

    items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    cart.total_price = sum(
        i.price * i.quantity for i in items
    )

    db.commit()
    db.refresh(cart)

    return {
        "message": "Item added to cart successfully",
        "cart_id": cart.id,
        "dish": dish.name,
        "quantity": item.quantity,
        "total_price": cart.total_price
    }


# VIEW CART
@router.get("/")
def view_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if not cart:
        return {
            "message": "Cart is empty",
            "items": [],
            "total_price": 0
        }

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
        "user_id": current_user.id,
        "restaurant_id": cart.restaurant_id,
        "items": result,
        "total_price": cart.total_price
    }


# CLEAR CART
@router.delete("/clear")
def clear_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    cart = db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).first()

    if not cart:
        return {
            "message": "Cart is already empty"
        }

    db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).delete(synchronize_session=False)

    db.delete(cart)
    db.commit()

    return {
        "message": "Cart cleared successfully",
        "user_id": current_user.id
    }
