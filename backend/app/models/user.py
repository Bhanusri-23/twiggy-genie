
from sqlalchemy import Column, Integer, String, Float
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)

    email = Column(
        String(150),
        unique=True,
        nullable=False
    )

    password = Column(String(255), nullable=False)

    city = Column(String(100), default="Chennai")

    diet = Column(String(50), default="veg")

    allergens = Column(String(250), default="")

    budget = Column(Float, default=500)

    # User role: customer or delivery_partner
    role = Column(
        String(30),
        nullable=False,
        default="customer"
    )
