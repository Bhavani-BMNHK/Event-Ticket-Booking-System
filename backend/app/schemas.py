from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserRegister(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role: str


class EventCreate(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    description: str | None = None
    event_code: str = Field(min_length=3, max_length=50)
    location: str = Field(min_length=2, max_length=150)
    event_date: datetime
    price: float = Field(gt=0)
    total_seats: int = Field(gt=0)


class EventUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=150)
    description: str | None = None
    location: str | None = Field(default=None, min_length=2, max_length=150)
    event_date: datetime | None = None
    price: float | None = Field(default=None, gt=0)
    total_seats: int | None = Field(default=None, gt=0)


class AddSeatsRequest(BaseModel):
    seats: int = Field(gt=0)


class BookingCreate(BaseModel):
    tickets: int = Field(gt=0)
