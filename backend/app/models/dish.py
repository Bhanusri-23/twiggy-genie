
from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from app.database import Base


class Dish(Base):
    __tablename__ = "dishes"

    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"))
    name = Column(String(150), nullable=False)
    description = Column(String(500))
    price = Column(Float, nullable=False)
    category = Column(String(100))
    is_veg = Column(Boolean, default=True)
    allergens = Column(String(250), default="")
    preparation_time = Column(Integer, default=15)
    is_available = Column(Boolean, default=True)
    image_url = Column(String(500), nullable=True)
