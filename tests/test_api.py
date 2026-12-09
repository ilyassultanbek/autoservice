from sqlalchemy.exc import OperationalError

from app.db import get_db
from app.main import app

from .conftest import CAR


# ---------- Көліктер: CRUD ----------
def test_create_and_get_car(client, car):
    r = client.get(f"/cars/{car['id']}")
    assert r.status_code == 200
    assert r.json()["plate_number"] == "123ABC02"


def test_list_cars(client, car):
    r = client.get("/cars")
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_update_car(client, car):
    r = client.put(f"/cars/{car['id']}", json={**CAR, "year": 2020})
    assert r.status_code == 200
    assert r.json()["year"] == 2020


def test_delete_car(client, car):
    assert client.delete(f"/cars/{car['id']}").status_code == 204
    assert client.get(f"/cars/{car['id']}").status_code == 404


def test_duplicate_plate_returns_409(client, car):
    assert client.post("/cars", json=CAR).status_code == 409


def test_validation_error_returns_422(client):
    bad = {**CAR, "year": 1800, "owner_phone": "abc"}
    assert client.post("/cars", json=bad).status_code == 422


# ---------- Тапсырыстар: CRUD ----------
def test_order_crud(client, car):
    order = {"car_id": car["id"], "description": "Май ауыстыру", "price": 25000}
    r = client.post("/orders", json=order)
    assert r.status_code == 201
    oid = r.json()["id"]

    r = client.put(f"/orders/{oid}", json={**order, "status": "done"})
    assert r.status_code == 200 and r.json()["status"] == "done"

    r = client.get("/orders", params={"status": "done"})
    assert [o["id"] for o in r.json()] == [oid]

    assert client.delete(f"/orders/{oid}").status_code == 204
    assert client.get(f"/orders/{oid}").status_code == 404


def test_order_for_missing_car_returns_400(client):
    r = client.post("/orders", json={"car_id": 999, "description": "Тест", "price": 0})
    assert r.status_code == 400


def test_file_upload_saves_link_in_db(client, car, monkeypatch):
    monkeypatch.setattr("app.storage.upload_file", lambda oid, name, f, ct: f"orders/{oid}/x_{name}")
    oid = client.post("/orders", json={"car_id": car["id"], "description": "Тест"}).json()["id"]
    r = client.post(f"/orders/{oid}/file", files={"file": ("akt.pdf", b"%PDF-1.4", "application/pdf")})
    assert r.status_code == 200
    assert r.json()["file_name"] == "akt.pdf"


# ---------- 1.1.0: статистика ----------
def test_stats(client, car):
    r1 = client.post("/orders", json={"car_id": car["id"], "description": "Май ауыстыру", "status": "done", "price": 1000})
    r2 = client.post("/orders", json={"car_id": car["id"], "description": "Тежегіш жөндеу", "status": "new", "price": 500})
    assert r1.status_code == 201 and r2.status_code == 201
    s = client.get("/stats").json()
    assert s["cars_total"] == 1
    assert s["orders_total"] == 2
    assert s["revenue_done"] == 1000


# ---------- Аутентификация және рөлдер ----------
def test_api_key_roles(client, monkeypatch):
    monkeypatch.setenv("ADMIN_API_KEY", "admin-k")
    monkeypatch.setenv("VIEWER_API_KEY", "viewer-k")
    assert client.get("/cars").status_code == 401
    assert client.get("/cars", headers={"X-API-Key": "viewer-k"}).status_code == 200
    assert client.post("/cars", json=CAR, headers={"X-API-Key": "viewer-k"}).status_code == 403
    assert client.post("/cars", json=CAR, headers={"X-API-Key": "admin-k"}).status_code == 201


# ---------- DB қолжетімсіз: 503, ал /health тірі ----------
def test_db_down_returns_503(client):
    def broken_db():
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))
        yield  # noqa  (generator болуы үшін)

    app.dependency_overrides[get_db] = broken_db
    r = client.get("/cars")
    assert r.status_code == 503
    assert client.get("/health").status_code == 200


def test_metrics(client):
    client.get("/health")
    r = client.get("/metrics")
    assert r.status_code == 200
    assert "http_requests_total" in r.text
