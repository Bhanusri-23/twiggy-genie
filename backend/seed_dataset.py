
from app.database import SessionLocal
from app.models.restaurant import Restaurant
from app.models.dish import Dish

TARGET_RESTAURANTS = 120
DISHES_PER_RESTAURANT = 25

# Synthetic sample restaurant data for development/evaluation.
LOCALITIES = [
    "Anna Nagar", "T Nagar", "Velachery", "Adyar",
    "Tambaram", "Porur", "Guindy", "OMR",
    "Mylapore", "Nungambakkam", "Chromepet", "Medavakkam"
]

RESTAURANT_PREFIXES = [
    "Annapurna", "Spice Route", "Green Leaf", "Royal Kitchen",
    "Urban Tiffin", "Southern Flavours", "Food Junction",
    "Madras Meals", "Taste Hub", "Golden Plate",
    "Curry House", "Dosa Corner", "Saffron Kitchen",
    "Heritage Foods", "Fresh Feast"
]

DISHES = [
    ("Idli Sambar", 60, "Breakfast", True, "none", 10),
    ("Masala Dosa", 100, "Breakfast", True, "none", 15),
    ("Plain Dosa", 80, "Breakfast", True, "none", 12),
    ("Pongal", 90, "Breakfast", True, "milk", 12),
    ("Poori Masala", 100, "Breakfast", True, "wheat", 15),
    ("Veg Meals", 150, "Main Course", True, "none", 20),
    ("South Indian Thali", 180, "Main Course", True, "milk", 20),
    ("Paneer Butter Masala", 220, "Main Course", True, "milk", 15),
    ("Veg Fried Rice", 150, "Main Course", True, "soy", 15),
    ("Veg Noodles", 140, "Main Course", True, "wheat,soy", 15),
    ("Gobi Manchurian", 160, "Starter", True, "soy", 15),
    ("Mushroom Pepper Fry", 180, "Starter", True, "none", 15),
    ("Chilli Paneer", 190, "Starter", True, "milk,soy", 15),
    ("Dal Tadka", 160, "Main Course", True, "none", 15),
    ("Jeera Rice", 130, "Main Course", True, "none", 12),
    ("Chicken Biryani", 250, "Main Course", False, "none", 25),
    ("Mutton Biryani", 320, "Main Course", False, "none", 30),
    ("Chicken Fried Rice", 210, "Main Course", False, "soy,egg", 20),
    ("Chicken 65", 220, "Starter", False, "none", 20),
    ("Egg Fried Rice", 170, "Main Course", False, "egg,soy", 15),
    ("Fish Curry", 240, "Main Course", False, "fish", 25),
    ("Prawn Masala", 280, "Main Course", False, "shellfish", 25),
    ("French Fries", 90, "Snacks", True, "none", 10),
    ("Veg Burger", 150, "Snacks", True, "wheat,milk", 15),
    ("Gulab Jamun", 70, "Dessert", True, "milk", 10),
]


def create_restaurant_name(index):
    prefix = RESTAURANT_PREFIXES[index % len(RESTAURANT_PREFIXES)]
    locality = LOCALITIES[index % len(LOCALITIES)]
    return f"{prefix} {locality} {index + 1:03d}"


def main():
    db = SessionLocal()

    try:
        restaurants = db.query(Restaurant).order_by(Restaurant.id).all()

        if len(restaurants) > TARGET_RESTAURANTS:
            raise ValueError(
                f"Database already has {len(restaurants)} restaurants. "
                f"Target is {TARGET_RESTAURANTS}. No records were added."
            )

        # Add restaurants until the target count is reached.
        existing_names = {r.name for r in restaurants}

        index = 0
        while len(restaurants) < TARGET_RESTAURANTS:
            name = create_restaurant_name(index)
            index += 1

            if name in existing_names:
                continue

            locality = LOCALITIES[index % len(LOCALITIES)]

            restaurant = Restaurant(
                name=name,
                city="Chennai",
                address=f"{locality}, Chennai, Tamil Nadu",
                cuisine=[
                    "South Indian",
                    "North Indian",
                    "Chinese",
                    "Multi Cuisine",
                    "Continental",
                ][index % 5],
                rating=round(3.5 + (index % 15) / 10, 1),
                delivery_time=25 + (index % 25),
                is_open=True,
                is_veg_available=True,
            )

            db.add(restaurant)
            db.flush()

            restaurants.append(restaurant)
            existing_names.add(name)

        # Add dishes until every restaurant has 25 dish records.
        for restaurant in restaurants:
            current_count = (
                db.query(Dish)
                .filter(Dish.restaurant_id == restaurant.id)
                .count()
            )

            if current_count >= DISHES_PER_RESTAURANT:
                continue

            existing_dish_names = {
                dish.name
                for dish in db.query(Dish)
                .filter(Dish.restaurant_id == restaurant.id)
                .all()
            }

            added = 0

            for dish_data in DISHES:
                if current_count + added >= DISHES_PER_RESTAURANT:
                    break

                name, price, category, is_veg, allergens, prep_time = dish_data

                if name in existing_dish_names:
                    continue

                db.add(
                    Dish(
                        restaurant_id=restaurant.id,
                        name=name,
                        description=f"Sample {name} from {restaurant.name}",
                        price=price,
                        category=category,
                        is_veg=is_veg,
                        allergens=allergens,
                        preparation_time=prep_time,
                        is_available=True,
                        image_url=None,
                    )
                )

                existing_dish_names.add(name)
                added += 1

        db.commit()

        restaurant_count = db.query(Restaurant).count()
        dish_count = db.query(Dish).count()

        print("\n===== DATASET SEED RESULTS =====")
        print("Total restaurants:", restaurant_count)
        print("Total dishes:", dish_count)

        if restaurant_count == TARGET_RESTAURANTS:
            print("Restaurant target: PASSED")
        else:
            print("Restaurant target: NOT MET")

        if dish_count == TARGET_RESTAURANTS * DISHES_PER_RESTAURANT:
            print("Dish target: PASSED")
        else:
            print("Dish target: NOT MET")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
