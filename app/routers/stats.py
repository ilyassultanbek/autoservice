"""1.1.0 нұсқасында қосылған: автосервис статистикасы."""
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..auth import check_api_key
from ..db import get_db
from ..models import Car, RepairOrder

router = APIRouter(prefix="/stats", tags=["Статистика (1.1.0)"],
                   dependencies=[Depends(check_api_key)])


@router.get("")
def get_stats(db: Session = Depends(get_db)):
    by_status = dict(
        db.execute(select(RepairOrder.status, func.count()).group_by(RepairOrder.status)).all()
    )
    revenue = db.scalar(
        select(func.coalesce(func.sum(RepairOrder.price), 0)).where(RepairOrder.status == "done")
    )
    return {
        "cars_total": db.scalar(select(func.count()).select_from(Car)),
        "orders_total": sum(by_status.values()),
        "orders_by_status": by_status,
        "revenue_done": float(revenue or 0),
    }
