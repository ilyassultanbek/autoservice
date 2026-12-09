"""Көліктер: толық CRUD."""
from fastapi import APIRouter, Depends, Header, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..audit import write_audit
from ..auth import check_api_key
from ..db import get_db
from ..models import Car
from ..schemas import CarCreate, CarOut, CarUpdate

router = APIRouter(prefix="/cars", tags=["Көліктер"],
                   dependencies=[Depends(check_api_key)])


def _get_or_404(db: Session, car_id: int) -> Car:
    car = db.get(Car, car_id)
    if not car:
        raise HTTPException(404, "Көлік табылмады")
    return car


@router.post("", response_model=CarOut, status_code=201)
def create_car(data: CarCreate, db: Session = Depends(get_db),
               x_user: str = Header("anonymous")):
    car = Car(**data.model_dump())
    db.add(car)
    try:
        db.flush()  # id алу үшін
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Бұл мемлекеттік нөмір тіркелген")
    write_audit(db, x_user, "CREATE", "cars", car.id, data.model_dump())
    db.commit()
    db.refresh(car)
    return car


@router.get("", response_model=list[CarOut])
def list_cars(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
              db: Session = Depends(get_db)):
    return db.scalars(select(Car).order_by(Car.id).limit(limit).offset(offset)).all()


@router.get("/{car_id}", response_model=CarOut)
def get_car(car_id: int, db: Session = Depends(get_db)):
    return _get_or_404(db, car_id)


@router.put("/{car_id}", response_model=CarOut)
def update_car(car_id: int, data: CarUpdate, db: Session = Depends(get_db),
               x_user: str = Header("anonymous")):
    car = _get_or_404(db, car_id)
    for field, value in data.model_dump().items():
        setattr(car, field, value)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Бұл мемлекеттік нөмір тіркелген")
    write_audit(db, x_user, "UPDATE", "cars", car.id, data.model_dump())
    db.commit()
    db.refresh(car)
    return car


@router.delete("/{car_id}", status_code=204)
def delete_car(car_id: int, db: Session = Depends(get_db),
               x_user: str = Header("anonymous")):
    car = _get_or_404(db, car_id)
    write_audit(db, x_user, "DELETE", "cars", car.id, {"plate_number": car.plate_number})
    db.delete(car)
    db.commit()
