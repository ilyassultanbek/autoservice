"""Қарапайым аутентификация: API-кілт және екі рөл.

  admin  — барлық әрекет (GET/POST/PUT/DELETE)
  viewer — тек оқу (GET)

Кілттер .env-те: ADMIN_API_KEY, VIEWER_API_KEY.
Екеуі де бос болса — аутентификация өшірулі (локальді тексеру үшін ыңғайлы).
"""
import os
import secrets

from fastapi import Header, HTTPException, Request

READ_METHODS = {"GET", "HEAD", "OPTIONS"}


def _role_for(key: str | None) -> str | None:
    if not key:
        return None
    admin = os.getenv("ADMIN_API_KEY", "")
    viewer = os.getenv("VIEWER_API_KEY", "")
    # compare_digest — уақыт бойынша шабуылдан қорғайды
    if admin and secrets.compare_digest(key, admin):
        return "admin"
    if viewer and secrets.compare_digest(key, viewer):
        return "viewer"
    return None


def check_api_key(request: Request, x_api_key: str | None = Header(None)) -> None:
    if not os.getenv("ADMIN_API_KEY") and not os.getenv("VIEWER_API_KEY"):
        return  # аутентификация өшірулі
    role = _role_for(x_api_key)
    if role is None:
        raise HTTPException(401, "API кілт жоқ немесе қате (X-API-Key)")
    if request.method not in READ_METHODS and role != "admin":
        raise HTTPException(403, "viewer рөлі тек оқи алады")
