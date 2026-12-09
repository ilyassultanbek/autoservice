"""Дерекқор кестелері.

cars (көліктер)  1 ──── N  repair_orders (жөндеу тапсырыстары)
audit_log — кім, не істеді, қашан (өзгерістер журналы)
"""
from datetime import datetime

from sqlalchemy import ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class Car(Base):
    __tablename__ = "cars"

    id: Mapped[int] = mapped_column(primary_key=True)
    plate_number: Mapped[str] = mapped_column(String(15), unique=True, index=True)
    brand: Mapped[str] = mapped_column(String(50))
    model: Mapped[str] = mapped_column(String(50))
    year: Mapped[int]
    owner_name: Mapped[str] = mapped_column(String(100))
    owner_phone: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    # Көлік өшірілсе, оның тапсырыстары да өшеді
    orders: Mapped[list["RepairOrder"]] = relationship(
        back_populates="car", cascade="all, delete-orphan"
    )


class RepairOrder(Base):
    __tablename__ = "repair_orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    # FOREIGN KEY → cars.id
    car_id: Mapped[int] = mapped_column(
        ForeignKey("cars.id", ondelete="CASCADE"), index=True
    )
    description: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="new")
    price: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    # MinIO-дағы файл: bucket ішіндегі кілті және бастапқы аты
    file_key: Mapped[str | None] = mapped_column(String(300))
    file_name: Mapped[str | None] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now()
    )

    car: Mapped[Car] = relationship(back_populates="orders")


class AuditLog(Base):
    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(primary_key=True)
    actor: Mapped[str] = mapped_column(String(100))      # кім
    action: Mapped[str] = mapped_column(String(20))      # не: CREATE / UPDATE / DELETE / UPLOAD
    entity: Mapped[str] = mapped_column(String(50))      # қай кесте
    entity_id: Mapped[int]
    details: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())  # қашан
