from datetime import datetime, timezone
from pathlib import Path
import os
import secrets

from fastapi import HTTPException, Request
from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse

from app import beta
from app.auth import WEB_SESSION_COOKIE, valid_beta_cookie, validate_init_data, web_session_user
from app.config import get_settings
from app.db import SessionLocal
from app.players import is_bound_admin

def preview_enabled() -> bool:
    flag = Path(os.environ.get("DATA_DIR", "/app/data")) / "winter-preview-only"
    return flag.is_file()


def is_preview_owner(request: Request) -> bool:
    init_data = request.headers.get("X-Telegram-Init-Data")
    if init_data:
        token = get_settings().telegram_bot_token
        if not token:
            return False
        try:
            return is_bound_admin(int(validate_init_data(init_data, token)["user"]["id"]))
        except (HTTPException, KeyError, TypeError, ValueError):
            return False
    session = request.cookies.get(WEB_SESSION_COOKIE)
    if not session:
        return False
    with SessionLocal() as db:
        user = web_session_user(db, session)
        return user is not None and is_bound_admin(user.telegram_id)


async def preview_gate(request: Request, call_next):
    path = request.url.path.rstrip("/")
    if beta.deployed():
        wants_admin = request.headers.get("X-Kovcheg-Entry") == "admin"
        opening = path == "/winter-opening" and request.method == "GET"
        admin = (opening or wants_admin) and await run_in_threadpool(is_preview_owner, request)
        if opening:
            response = JSONResponse(
                {"active": False, "beta": True, "owner": admin},
                headers={"Cache-Control": "private, no-store", "Vary": "Cookie, X-Telegram-Init-Data"},
            )
            if not valid_beta_cookie(request.cookies.get(beta.GUEST_COOKIE)):
                response.set_cookie(beta.GUEST_COOKIE, secrets.token_urlsafe(32), max_age=30 * 86400,
                                    secure=True, httponly=True, samesite="lax")
            return response
        if path.startswith("/api/"):
            authorized = bool(admin and wants_admin)
            if not authorized:
                if path.startswith("/api/admin/"):
                    return JSONResponse({"detail": "Требуется вход администратора"}, status_code=403)
                if (request.method not in ("GET", "HEAD", "OPTIONS")
                        and not (request.method == "POST" and beta.gameplay_write(path))
                        or path == "/api/arcade/clicker/state"):
                    return JSONResponse({"detail": beta.MESSAGE, "code": "beta_disabled"}, status_code=403,
                                        headers={"Cache-Control": "no-store"})
            token = beta.admin_entry.set(authorized)
            try:
                return await call_next(request)
            finally:
                beta.admin_entry.reset(token)
        return await call_next(request)

    if request.method == "GET" and request.url.path == "/winter-opening":
        active = preview_enabled()
        owner = active and await run_in_threadpool(is_preview_owner, request)
        return JSONResponse(
            {
                "active": active,
                "owner": owner,
                "server_now": int(datetime.now(timezone.utc).timestamp() * 1000),
            },
            headers={"Cache-Control": "private, no-store", "Vary": "Cookie, X-Telegram-Init-Data"},
        )
    if request.url.path.startswith("/api/") and preview_enabled():
        if not await run_in_threadpool(is_preview_owner, request):
            return JSONResponse(
                {"detail": "Не справляемся с экономикой! Релиз совсем скоро...", "code": "winter_preview"},
                status_code=423,
                headers={"Cache-Control": "no-store"},
            )
    return await call_next(request)
