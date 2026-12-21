
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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
    ai_chat
)

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering and delivery tracking platform",
    version="1.1.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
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


@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie!",
        "status": "Backend is running"
    }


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
        "version": "1.1.0",
        "features": [
            "Restaurant Management",
            "Dish Management",
            "Cart Management",
            "Order Management",
            "User Authentication",
            "Gemini AI Chat",
            "MCP Integration",
            "Delivery Partner Assignment",
            "Simulated Delivery Tracking",
            "Delivery Location Coordinates"
        ]
    }
