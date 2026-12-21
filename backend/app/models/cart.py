
from sqlalchemy import Column, Integer, Float, ForeignKey
from app.database import Base


class Cart(Base):
    __tablename__ = "carts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, default=1)
    restaurant_id = Column(
        Integer,
        ForeignKey("restaurants.id"),
        nullable=False
    )
    total_price = Column(Float, default=0.0)


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, index=True)
    cart_id = Column(
        Integer,
        ForeignKey("carts.id"),
        nullable=False
    )
    dish_id = Column(
        Integer,
        ForeignKey("dishes.id"),
        nullable=False
    )
    quantity = Column(Integer, default=1)
    price = Column(Float, nullable=False)
