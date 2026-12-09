"""Кіріс/шығыс деректердің пішімі және ВАЛИДАЦИЯ.
Қате дерек келсе, FastAPI өзі 422 қатесін қайтарады."""
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

OrderStatus = Literal["new", "in_progress", "done", "cancelled"]


# ---------- Көліктер ----------
class CarBase(BaseModel):
    plate_number: str = Field(pattern=r"^[A-Z0-9]{5,10}$", examples=["123ABC02"])
    brand: str = Field(min_length=1, max_length=50, examples=["Toyota"])
    model: str = Field(min_length=1, max_length=50, examples=["Camry"])
    year: int = Field(ge=1950, le=2027)
    owner_name: str = Field(min_length=2, max_length=100, examples=["Асқар Серікұлы"])
    owner_phone: str = Field(pattern=r"^\+?[0-9]{10,15}$", examples=["+77011234567"])


class CarCreate(CarBase):
    pass


class CarUpdate(CarBase):
    pass


class CarOut(CarBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


# ---------- Жөндеу тапсырыстары ----------
class OrderBase(BaseModel):
    car_id: int = Field(gt=0)
    description: str = Field(min_length=3, max_length=2000, examples=["Май ауыстыру"])
    status: OrderStatus = "new"
    price: Decimal = Field(ge=0, max_digits=12, decimal_places=2, default=0)


class OrderCreate(OrderBase):
    pass


class OrderUpdate(OrderBase):
    pass


class OrderOut(OrderBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    file_name: str | None
    created_at: datetime
    updated_at: datetime
