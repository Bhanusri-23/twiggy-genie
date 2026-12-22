
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from sqlalchemy import inspect, text

from app.database import Base, engine

# Import database models
from app.models import (
    Restaurant,
    Dish,
    Cart,
    CartItem,
    Order,
    User,
    OrderConfirmation
)

# Import API routers
from app.routers import (
    restaurants,
    dishes,
    cart,
    orders,
    auth,
    ai_chat,
    gps
)


# Create database tables
Base.metadata.create_all(bind=engine)


# Safe database migration
def migrate_database():

    inspector = inspect(engine)
    tables = inspector.get_table_names()

    with engine.begin() as connection:

        # Users table migration
        if "users" in tables:

            user_columns = [
                column["name"]
                for column in inspector.get_columns("users")
            ]

            if "role" not in user_columns:
                connection.execute(
                    text(
                        "ALTER TABLE users "
                        "ADD COLUMN role VARCHAR(30) "
                        "NOT NULL DEFAULT 'customer'"
                    )
                )
                print("Migration: users.role added.")

        # Orders table migration
        if "orders" in tables:

            order_columns = [
                column["name"]
                for column in inspector.get_columns("orders")
            ]

            if "location_updated_at" not in order_columns:
                connection.execute(
                    text(
                        "ALTER TABLE orders "
                        "ADD COLUMN location_updated_at DATETIME"
                    )
                )
                print("Migration: location_updated_at added.")

            if "delivery_partner_user_id" not in order_columns:
                connection.execute(
                    text(
                        "ALTER TABLE orders "
                        "ADD COLUMN delivery_partner_user_id INTEGER"
                    )
                )
                print(
                    "Migration: delivery_partner_user_id added."
                )

    print("Database migration completed.")


migrate_database()


# FastAPI application
app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering and live delivery tracking platform",
    version="1.3.0"
)


# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(restaurants.router)
app.include_router(dishes.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(auth.router)
app.include_router(ai_chat.router)
app.include_router(gps.router)


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "application": "Twiggy Genie API"
    }


@app.get("/api")
def api_info():
    return {
        "project": "Twiggy Genie",
        "version": "1.3.0",
        "features": [
            "Restaurant Management",
            "Dish Management",
            "Cart Management",
            "Order Management",
            "User Authentication",
            "Gemini AI Chat",
            "MCP Integration",
            "Delivery Partner Assignment",
            "Live GPS Tracking",
            "GPS Location Timestamp",
            "Delivery Partner Authentication"
        ]
    }


# Serve React frontend
BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIST = BASE_DIR / "frontend" / "dist"

if not FRONTEND_DIST.exists():
    raise RuntimeError(
        "Frontend build folder not found. "
        "Run 'npm run build' inside the frontend folder first."
    )

app.mount(
    "/",
    StaticFiles(directory=str(FRONTEND_DIST), html=True),
    name="frontend"
)
