
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect, text

from app.database import Base, engine

# Models
from app.models.restaurant import Restaurant
from app.models.dish import Dish
from app.models.cart import Cart, CartItem
from app.models.order import Order
from app.models.user import User

# Routers
from app.routers import (
    restaurants,
    dishes,
    cart,
    orders,
    auth,
    ai_chat,
    gps,
)


# Create database tables
Base.metadata.create_all(bind=engine)


# Database migration
def migrate_database():
    inspector = inspect(engine)

    if "orders" not in inspector.get_table_names():
        return

    columns = [
        column["name"]
        for column in inspector.get_columns("orders")
    ]

    migration_columns = {
        "delivery_partner_user_id": "INTEGER",
        "delivery_latitude": "FLOAT",
        "delivery_longitude": "FLOAT",
        "location_updated_at": "DATETIME",
        "tracking_mode": "VARCHAR(50)",
    }

    with engine.begin() as connection:
        for column_name, column_type in migration_columns.items():
            if column_name not in columns:
                connection.execute(
                    text(
                        f"ALTER TABLE orders "
                        f"ADD COLUMN {column_name} {column_type}"
                    )
                )

    print("Database migration completed.")


migrate_database()


# FastAPI application
app = FastAPI(
    title="Twiggy Genie API",
    description="AI-Powered Food Ordering Platform",
    version="1.0.0",
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",

        # Deployed frontend
        "https://twiggy-genie-frontend-s057.onrender.com",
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


# Root endpoint
@app.get("/")
def root():
    return {
        "message": "Welcome to Twiggy Genie!",
        "status": "API is running",
        "docs": "/docs",
        "health": "/health"
    }


# Health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Twiggy Genie API is running"
    }


# API information
@app.get("/api")
def api_info():
    return {
        "message": "Welcome to Twiggy Genie API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


# Serve React frontend only when build folder exists
BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIST = BASE_DIR / "frontend" / "dist"

if FRONTEND_DIST.exists():
    app.mount(
        "/",
        StaticFiles(directory=str(FRONTEND_DIST), html=True),
        name="frontend"
    )
else:
    print("Frontend build not found. Running API-only mode.")
