import hashlib, hmac, secrets
from argon2 import PasswordHasher
from fastapi import HTTPException, Request, Response
from .config import settings

ph = PasswordHasher()

def hash_password(password: str) -> str:
    return ph.hash(password)

def verify_password(hash_value: str, password: str) -> bool:
    try:
        return ph.verify(hash_value, password)
    except Exception:
        return False

def make_session(user_id: int) -> str:
    raw = f"{user_id}:{secrets.token_urlsafe(32)}"
    sig = hmac.new(settings.secret_key.encode(), raw.encode(), hashlib.sha256).hexdigest()
    return f"{raw}.{sig}"

def read_session(value: str) -> int | None:
    try:
        raw, sig = value.rsplit(".", 1)
        expected = hmac.new(settings.secret_key.encode(), raw.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            return None
        return int(raw.split(":", 1)[0])
    except Exception:
        return None

def set_session(response: Response, user_id: int):
    response.set_cookie(
        settings.session_cookie_name,
        make_session(user_id),
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=settings.session_max_age,
    )

def get_current_user_id(request: Request) -> int:
    value = request.cookies.get(settings.session_cookie_name)
    user_id = read_session(value) if value else None
    if not user_id:
        raise HTTPException(401, "Não autenticado")
    return user_id

def require_csrf(request: Request):
    # Para o MVP same-site, o cookie SameSite=Lax reduz o risco.
    # Operações mutáveis autenticadas exigem o header customizado.
    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        if request.headers.get("X-CSRF-Token") != "demo-csrf-token":
            raise HTTPException(403, "CSRF inválido")
