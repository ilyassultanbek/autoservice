"""Жөндеу тапсырыстары: толық CRUD + файл жүктеу/алу (MinIO)."""
from fastapi import APIRouter, Depends, File, Header, HTTPException, Query, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import storage
from ..audit import write_audit
from ..auth import check_api_key
from ..db import get_db
from ..models import Car, RepairOrder
from ..schemas import OrderCreate, OrderOut, OrderStatus, OrderUpdate

router = APIRouter(prefix="/orders", tags=["Жөндеу тапсырыстары"],
                   dependencies=[Depends(check_api_key)])


def _get_or_404(db: Session, order_id: int) -> RepairOrder:
    order = db.get(RepairOrder, order_id)
    if not order:
        raise HTTPException(404, "Тапсырыс табылмады")
    return order


def _check_car(db: Session, car_id: int):
    if not db.get(Car, car_id):
        raise HTTPException(400, f"car_id={car_id} көлік жоқ")


@router.post("", response_model=OrderOut, status_code=201)
def create_order(data: OrderCreate, db: Session = Depends(get_db),
                 x_user: str = Header("anonymous")):
    _check_car(db, data.car_id)
    order = RepairOrder(**data.model_dump())
    db.add(order)
    db.flush()
    write_audit(db, x_user, "CREATE", "repair_orders", order.id, data.model_dump())
    db.commit()
    db.refresh(order)
    return order


@router.get("", response_model=list[OrderOut])
def list_orders(car_id: int | None = None, status: OrderStatus | None = None,
                limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
                db: Session = Depends(get_db)):
    q = select(RepairOrder).order_by(RepairOrder.id)
    if car_id is not None:
        q = q.where(RepairOrder.car_id == car_id)
    if status is not None:
        q = q.where(RepairOrder.status == status)
    return db.scalars(q.limit(limit).offset(offset)).all()


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db)):
    return _get_or_404(db, order_id)


@router.put("/{order_id}", response_model=OrderOut)
def update_order(order_id: int, data: OrderUpdate, db: Session = Depends(get_db),
                 x_user: str = Header("anonymous")):
    order = _get_or_404(db, order_id)
    _check_car(db, data.car_id)
    for field, value in data.model_dump().items():
        setattr(order, field, value)
    write_audit(db, x_user, "UPDATE", "repair_orders", order.id, data.model_dump())
    db.commit()
    db.refresh(order)
    return order


@router.delete("/{order_id}", status_code=204)
def delete_order(order_id: int, db: Session = Depends(get_db),
                 x_user: str = Header("anonymous")):
    order = _get_or_404(db, order_id)
    if order.file_key:
        storage.delete_file(order.file_key)
    write_audit(db, x_user, "DELETE", "repair_orders", order.id, {"car_id": order.car_id})
    db.delete(order)
    db.commit()


# ---------- Файлдар (MinIO) ----------
@router.post("/{order_id}/file", response_model=OrderOut)
def upload_order_file(order_id: int, file: UploadFile = File(...),
                      db: Session = Depends(get_db),
                      x_user: str = Header("anonymous")):
    order = _get_or_404(db, order_id)
    key = storage.upload_file(order.id, file.filename or "file", file.file, file.content_type)
    if order.file_key:  # ескі файлды ауыстырамыз
        storage.delete_file(order.file_key)
    order.file_key = key            # bucket ішіндегі сілтеме DB-да сақталады
    order.file_name = file.filename
    write_audit(db, x_user, "UPLOAD", "repair_orders", order.id, {"file": file.filename})
    db.commit()
    db.refresh(order)
    return order


@router.get("/{order_id}/file")
def download_order_file(order_id: int, db: Session = Depends(get_db)):
    order = _get_or_404(db, order_id)
    if not order.file_key:
        raise HTTPException(404, "Бұл тапсырысқа файл тіркелмеген")
    obj = storage.get_file(order.file_key)
    return StreamingResponse(
        obj.stream(32 * 1024),
        media_type=obj.headers.get("Content-Type", "application/octet-stream"),
        headers={"Content-Disposition": f'attachment; filename="order_{order.id}_file"'},
    )
