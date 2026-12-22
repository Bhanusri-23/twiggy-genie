
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime

from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, nullable=False)

    restaurant_id = Column(
        Integer,
        ForeignKey("restaurants.id"),
        nullable=False
    )

    total_price = Column(Float, nullable=False)

    status = Column(String(50), default="PLACED")

    # Delivery partner details
    delivery_boy_name = Column(String(100), nullable=True)
    delivery_boy_phone = Column(String(20), nullable=True)

    # Linked delivery partner user account
    delivery_partner_user_id = Column(
        Integer,
        nullable=True
    )

    # GPS coordinates
    delivery_latitude = Column(Float, nullable=True)
    delivery_longitude = Column(Float, nullable=True)

    # GPS update timestamp
    location_updated_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    # SIMULATED or GPS
    tracking_mode = Column(
        String(20),
        default="SIMULATED"
    )
