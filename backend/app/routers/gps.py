
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.order import Order
from app.models.user import User
from app.auth_utils import get_current_user


router = APIRouter(
    prefix="/gps",
    tags=["Live GPS Tracking"]
)


class GPSLocation(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


# 1. ASSIGN DELIVERY PARTNER

@router.put("/assign/{order_id}")
def assign_delivery_partner(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can assign delivery partners"
        )

    partner = db.query(User).filter(
        User.email == "testuser2@gmail.com",
        User.role == "delivery_partner"
    ).first()

    if not partner:
        raise HTTPException(
            status_code=404,
            detail="Delivery partner account not found"
        )

    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status != "PLACED":
        raise HTTPException(
            status_code=400,
            detail="Partner can only be assigned to a newly placed order"
        )

    order.delivery_partner_user_id = partner.id
    order.delivery_boy_name = partner.name

    db.commit()
    db.refresh(order)

    return {
        "message": "Delivery partner assigned successfully",
        "order_id": order.id,
        "partner_id": partner.id,
        "partner_name": partner.name
    }


# 2. UPDATE DELIVERY PARTNER LOCATION

@router.post("/update/{order_id}")
def update_delivery_location(
    order_id: int,
    location: GPSLocation,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "delivery_partner":
        raise HTTPException(
            status_code=403,
            detail="Only delivery partners can update GPS location"
        )

    order = db.query(Order).filter(
        Order.id == order_id,
        Order.delivery_partner_user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Assigned order not found"
        )

    if order.status != "OUT_FOR_DELIVERY":
        raise HTTPException(
            status_code=400,
            detail="GPS tracking is allowed only during delivery"
        )

    order.delivery_latitude = location.latitude
    order.delivery_longitude = location.longitude
    order.location_updated_at = datetime.now(timezone.utc)
    order.tracking_mode = "GPS"

    db.commit()
    db.refresh(order)

    return {
        "message": "GPS location updated successfully",
        "order_id": order.id,
        "latitude": order.delivery_latitude,
        "longitude": order.delivery_longitude,
        "tracking_mode": order.tracking_mode,
        "location_updated_at": order.location_updated_at
    }


# 3. CUSTOMER GET DELIVERY LOCATION

@router.get("/location/{order_id}")
def get_delivery_location(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return {
        "order_id": order.id,
        "latitude": order.delivery_latitude,
        "longitude": order.delivery_longitude,
        "tracking_mode": order.tracking_mode,
        "location_updated_at": (
            order.location_updated_at.isoformat()
            if order.location_updated_at else None
        )
    }
