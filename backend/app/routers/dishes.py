
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.models.dish import Dish
from app.models.restaurant import Restaurant

router = APIRouter(
    prefix="/dishes",
    tags=["Dishes"]
)


class DishCreate(BaseModel):
    restaurant_id: int
    name: str
    description: Optional[str] = None
    price: float
    category: Optional[str] = None
    is_veg: bool = True
    allergens: str = ""
    preparation_time: int = 15
    is_available: bool = True
    image_url: Optional[str] = None


@router.post("/")
def create_dish(
    data: DishCreate,
    db: Session = Depends(get_db)
):
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == data.restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    dish = Dish(**data.model_dump())

    db.add(dish)
    db.commit()
    db.refresh(dish)

    return {
        "message": "Dish created successfully",
        "dish_id": dish.id,
        "name": dish.name,
        "image_url": dish.image_url
    }


@router.get("/")
def get_dishes(
    restaurant_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Dish)

    if restaurant_id is not None:
        query = query.filter(
            Dish.restaurant_id == restaurant_id
        )

    return query.all()


@router.get("/{dish_id}")
def get_dish(
    dish_id: int,
    db: Session = Depends(get_db)
):
    dish = db.query(Dish).filter(
        Dish.id == dish_id
    ).first()

    if not dish:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    return dish
