# ---------- 1-кезең: тәуелділіктерді орнату (builder) ----------
FROM python:3.12-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---------- 2-кезең: жеңіл, соңғы кескін ----------
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# root емес пайдаланушы (қауіпсіздік)
RUN useradd --create-home --uid 10001 appuser

WORKDIR /app
COPY --from=builder /install /usr/local
COPY app ./app

USER appuser
EXPOSE 8000

# Docker өзі тексеріп отырады: контейнер "healthy" ме
HEALTHCHECK --interval=15s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)" || exit 1

# APP_MODULE әдетте app.main:app. Rollback демосы үшін әдейі қате мән беріп,
# "сынық" нұсқа жинауға болады (docs/DEMO.md, 4-сценарий).
ARG APP_MODULE=app.main:app
ENV APP_MODULE=${APP_MODULE}
CMD ["sh", "-c", "exec uvicorn ${APP_MODULE} --host 0.0.0.0 --port 8000"]
