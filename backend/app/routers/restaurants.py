
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.models.restaurant import Restaurant

router = APIRouter(
    prefix="/restaurants",
    tags=["Restaurants"]
)


class RestaurantCreate(BaseModel):
    name: str
    city: str
    address: Optional[str] = None
    cuisine: Optional[str] = None
    rating: float = 0.0
    delivery_time: int = 30
    is_open: bool = True
    is_veg_available: bool = True


@router.post("/")
def create_restaurant(
    data: RestaurantCreate,
    db: Session = Depends(get_db)
):
    restaurant = Restaurant(**data.model_dump())

    db.add(restaurant)
    db.commit()
    db.refresh(restaurant)

    return {
        "message": "Restaurant created successfully",
        "restaurant_id": restaurant.id,
        "name": restaurant.name
    }


@router.get("/")
def search_restaurants(
    city: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Restaurant)

    if city:
        query = query.filter(Restaurant.city.ilike(f"%{city}%"))

    restaurants = query.all()

    return [
        {
            "id": r.id,
            "name": r.name,
            "city": r.city,
            "cuisine": r.cuisine,
            "rating": r.rating,
            "delivery_time": r.delivery_time,
            "is_open": r.is_open
        }
        for r in restaurants
    ]


@router.get("/{restaurant_id}")
def get_restaurant(
    restaurant_id: int,
    db: Session = Depends(get_db)
):
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    return restaurant
