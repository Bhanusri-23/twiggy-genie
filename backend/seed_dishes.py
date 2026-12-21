
from app.database import SessionLocal
from app.models.dish import Dish

db = SessionLocal()

try:
    existing = db.query(Dish).filter(
        Dish.restaurant_id == 1
    ).count()

    if existing > 0:
        print("Dishes already exist for Restaurant 1!")
    else:
        dishes = [
            Dish(
                restaurant_id=1,
                name="Paneer Butter Masala",
                description="Creamy paneer curry",
                price=220,
                category="Main Course",
                is_veg=True,
                allergens="milk",
                preparation_time=15,
                is_available=True
            ),
            Dish(
                restaurant_id=1,
                name="Chicken Biryani",
                description="Spicy chicken biryani",
                price=250,
                category="Biryani",
                is_veg=False,
                allergens="",
                preparation_time=20,
                is_available=True
            ),
            Dish(
                restaurant_id=1,
                name="Peanut Masala",
                description="Spicy peanut masala",
                price=150,
                category="Starter",
                is_veg=True,
                allergens="peanuts",
                preparation_time=10,
                is_available=True
            )
        ]

        db.add_all(dishes)
        db.commit()

        print("3 dishes added successfully!")

finally:
    db.close()

