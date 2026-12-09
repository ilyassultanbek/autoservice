"""Тесттер нағыз PostgreSQL/MinIO-сыз жүреді:
DB орнына жадтағы SQLite, MinIO функциялары monkeypatch арқылы ауыстырылады."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models  # noqa: F401  (кестелер Base-ке тіркелуі үшін)
from app.db import Base, get_db
from app.main import app


@pytest.fixture
def client(monkeypatch):
    # Әдепкіде аутентификация өшірулі (оны жеке тест тексереді)
    monkeypatch.delenv("ADMIN_API_KEY", raising=False)
    monkeypatch.delenv("VIEWER_API_KEY", raising=False)

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine, autoflush=False)

    def override_get_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


CAR = {
    "plate_number": "123ABC02",
    "brand": "Toyota",
    "model": "Camry",
    "year": 2018,
    "owner_name": "Асқар Серікұлы",
    "owner_phone": "+77011234567",
}


@pytest.fixture
def car(client):
    r = client.post("/cars", json=CAR)
    assert r.status_code == 201
    return r.json()
