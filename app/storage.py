"""MinIO (объектілік қойма) — тапсырысқа тіркелген файлдар (акт, сурет, PDF)."""
import uuid

from fastapi import HTTPException
from minio import Minio

from .config import MINIO_ACCESS_KEY, MINIO_BUCKET, MINIO_ENDPOINT, MINIO_SECRET_KEY

_client = Minio(
    MINIO_ENDPOINT,
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=False,        # локальді желіде http
    region="us-east-1",  # аймақты өзіміз береміз — кітапхана GetBucketLocation сұрамайды
)


def _unavailable(e: Exception):
    # S3Error болса, нақты кодын көрсетеміз (мыс. AccessDenied, NoSuchBucket)
    code = getattr(e, "code", None) or type(e).__name__
    print(f"[storage] MinIO қатесі: {e!r}", flush=True)  # docker compose logs app-та көрінеді
    return HTTPException(status_code=503, detail=f"Файл қоймасы қолжетімсіз: {code}")


def upload_file(order_id: int, filename: str, fileobj, content_type: str) -> str:
    key = f"orders/{order_id}/{uuid.uuid4().hex}_{filename}"
    try:
        _client.put_object(
            MINIO_BUCKET, key, fileobj,
            length=-1, part_size=10 * 1024 * 1024,
            content_type=content_type or "application/octet-stream",
        )
    except Exception as e:
        raise _unavailable(e)
    return key


def get_file(key: str):
    try:
        return _client.get_object(MINIO_BUCKET, key)
    except Exception as e:
        raise _unavailable(e)


def delete_file(key: str) -> None:
    try:
        _client.remove_object(MINIO_BUCKET, key)
    except Exception:
        pass  # файл өшпесе де, негізгі операция тоқтамайды
