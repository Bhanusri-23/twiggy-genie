
from sqlalchemy import Column, Integer, String, Float, Boolean
from app.database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    city = Column(String(100), nullable=False)
    address = Column(String(250))
    cuisine = Column(String(100))
    rating = Column(Float, default=0.0)
    delivery_time = Column(Integer)
    is_open = Column(Boolean, default=True)
    is_veg_available = Column(Boolean, default=True)
