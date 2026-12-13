
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app import models

from app.routers.auth import router as auth_router
from app.routers.events import router as events_router
from app.routers.bookings import (
    router as bookings_router,
    my_bookings_router,
)

# Create database tables if they do not exist
Base.metadata.create_all(bind=engine)

# Create FastAPI application
app = FastAPI(title="Event Ticket Booking System")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(auth_router)
app.include_router(events_router)
app.include_router(bookings_router)
app.include_router(my_bookings_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}

