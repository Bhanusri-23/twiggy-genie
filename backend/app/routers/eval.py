
import secrets
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from typing import Literal

import jwt
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from pwdlib import PasswordHash

from app.database import get_db
from app.models.user import User
from app.config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES


router = APIRouter(
    prefix="/api/eval",
    tags=["Evaluation"]
)

password_hash = PasswordHash.recommended()


class EvalTokenRequest(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"] = "veg"
    allergens: list[str] = Field(default_factory=list)
    city: str = "Chennai"
    budget: float = 500


@router.post("/token")
def create_eval_token(
    data: EvalTokenRequest,
    db: Session = Depends(get_db)
):
    # Validate budget
    if data.budget <= 0:
        raise HTTPException(
            status_code=400,
            detail="Budget must be greater than zero"
        )

    if not data.city.strip():
        raise HTTPException(
            status_code=400,
            detail="City cannot be empty"
        )

    # Generate a unique evaluation user
    unique_id = uuid4().hex

    user = User(
        name="Accenture Evaluation User",
        email=f"eval_{unique_id}@twiggy-genie.test",
        password=password_hash.hash(secrets.token_urlsafe(32)),
        city=data.city.strip(),
        diet=data.diet,
        allergens=",".join(
            allergen.strip().lower()
            for allergen in data.allergens
            if allergen.strip()
        ),
        budget=data.budget,
        role="customer"
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)

        # Generate JWT token
        expires_at = datetime.now(timezone.utc) + timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )

        token = jwt.encode(
            {
                "sub": str(user.id),
                "exp": expires_at
            },
            SECRET_KEY,
            algorithm=ALGORITHM
        )

        return {
            "token": token
        }

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not create evaluation token: {str(error)}"
        )
