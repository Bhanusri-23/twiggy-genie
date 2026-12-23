
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.database import Base, engine

# Import all models before create_all
from app.models.restaurant import Restaurant
from app.models.dish import Dish
from app.models.cart import Cart, CartItem
from app.models.order import Order
from app.models.user import User
from app.models.order_confirmation import OrderConfirmation

# Import API routers
from app.routers import (
    restaurants,
    dishes,
    cart,
    orders,
    auth,
    ai_chat,
    gps,
    eval,
)

# Import MCP server
from app.mcp_server.server import mcp

# Import dataset seeder
from seed_dataset import main as seed_dataset_main


# Create MCP ASGI application
mcp_app = mcp.streamable_http_app()


# Create database tables
Base.metadata.create_all(bind=engine)


# Database migration
def migrate_database():
    with engine.connect() as connection:

        existing_columns = connection.execute(
            text("PRAGMA table_info(orders)")
        ).fetchall()

        column_names = [
            column[1] for column in existing_columns
        ]

        order_columns = {
            "delivery_partner_user_id": "INTEGER",
            "delivery_latitude": "FLOAT",
            "delivery_longitude": "FLOAT",
            "location_updated_at": "DATETIME",
            "tracking_mode": "VARCHAR(50) DEFAULT 'SIMULATED'",
        }

        for column_name, column_type in order_columns.items():

            if column_name not in column_names:

                connection.execute(
                    text(
                        f"ALTER TABLE orders ADD COLUMN "
                        f"{column_name} {column_type}"
                    )
                )

        connection.commit()


migrate_database()


# Application lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):

    print("Checking Twiggy Genie dataset...")

    # Seed 120 restaurants and 3000 dishes if needed
    seed_dataset_main()

    print("Dataset seeding completed.")

    async with mcp.session_manager.run():

        print("Twiggy Genie API started")
        print("Twiggy Genie MCP server started")

        yield

        print("Twiggy Genie API shutting down")


# FastAPI application
app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering platform",
    version="1.0.0",
    lifespan=lifespan,
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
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
app.include_router(eval.router)


# Root endpoint
@app.get("/")
def root():
    return {
        "message": "Welcome to Twiggy Genie API",
        "status": "running",
    }


# Health endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Twiggy Genie API is running",
    }


# API information
@app.get("/api")
def api_info():
    return {
        "application": "Twiggy Genie",
        "description": "AI-powered food ordering platform",
        "version": "1.0.0",
        "status": "running",
    }


# MCP endpoint
app.mount("/mcp", mcp_app)


# Frontend static hosting
frontend_dist = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "..",
        "frontend",
        "dist",
    )
)

if os.path.isdir(frontend_dist):

    app.mount(
        "/",
        StaticFiles(
            directory=frontend_dist,
            html=True,
        ),
        name="frontend",
    )
