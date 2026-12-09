"""Автосервис API — негізгі файл."""
import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from .config import APP_VERSION
from .db import engine
from .routers import cars, orders, stats

app = FastAPI(title="Автосервис API", version=APP_VERSION)
app.include_router(cars.router)
app.include_router(orders.router)
app.include_router(stats.router)


# ---------- Метрикалар (Prometheus) ----------
REQUESTS = Counter(
    "http_requests_total", "Сұраныстар саны", ["method", "path", "status"]
)
LATENCY = Histogram(
    "http_request_duration_seconds", "Сұраныс өңделу уақыты (кешігу)", ["method", "path"]
)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    route = request.scope.get("route")
    path = route.path if route else "unmatched"  # /cars/{car_id} түрінде (әр id бөлек болмауы үшін)
    if path != "/metrics":
        REQUESTS.labels(request.method, path, response.status_code).inc()
        LATENCY.labels(request.method, path).observe(time.perf_counter() - start)
    return response


# ---------- DB қолжетімсіз болса: қосымша құламайды, 503 қайтарады ----------
@app.exception_handler(OperationalError)
async def db_unavailable_handler(request: Request, exc: OperationalError):
    return JSONResponse(
        status_code=503,
        content={"detail": "Дерекқор уақытша қолжетімсіз. Кейінірек қайталап көріңіз."},
    )


# ---------- Қызметтік эндпоинттер ----------
@app.get("/health", tags=["Қызметтік"])
def health():
    """Қосымша тірі ме? DB өшіп тұрса да 200 қайтарады, тек db: down көрсетеді."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_status = "up"
    except Exception:
        db_status = "down"
    return {"status": "ok", "version": APP_VERSION, "db": db_status}


@app.get("/metrics", tags=["Қызметтік"])
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
