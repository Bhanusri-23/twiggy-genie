
from sqlalchemy import text
from app.database import engine

dish_images = {
    "Paneer Butter Masala": "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=600",
    "Chicken Biryani": "https://images.unsplash.com/photo-1563379091339-03246963d96c?w=600",
    "Peanut Masala": "https://images.unsplash.com/photo-1599599810694-b5b37304c3e1?w=600"
}

try:
    with engine.begin() as connection:
        for dish_name, image_url in dish_images.items():
            result = connection.execute(
                text("""
                    UPDATE dishes
                    SET image_url = :image_url
                    WHERE name = :dish_name
                """),
                {
                    "image_url": image_url,
                    "dish_name": dish_name
                }
            )

            print(f"{dish_name}: {result.rowcount} row(s) updated")

    print("Dish images updated successfully!")

except Exception as error:
    print("Error:", error)
