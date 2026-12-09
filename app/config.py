"""Барлық баптаулар environment айнымалыларынан оқылады.
Құпиялар (пароль, кілт) кодта ЖОҚ — олар .env файлында (Git-ке түспейді)."""
import os

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

# PostgreSQL
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "autoservice")
DB_USER = os.getenv("POSTGRES_USER", "autoservice")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "")
DATABASE_URL = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# MinIO — қосымша root емес, өзінің ЖЕКЕ пайдаланушысымен қосылады
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_APP_ACCESS_KEY", "")
MINIO_SECRET_KEY = os.getenv("MINIO_APP_SECRET_KEY", "")
MINIO_BUCKET = os.getenv("MINIO_BUCKET", "repair-files")
