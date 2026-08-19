from datetime import timedelta
import re
from fastapi import FastAPI, Depends, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .config import settings
from .db import Base, engine, get_db
from .models import User, Appointment
from .schemas import RegisterIn, LoginIn, AppointmentIn, AppointmentOut
from .security import hash_password, verify_password, set_session, get_current_user_id, require_csrf
from .rate_limit import rate_limit
from .email_service import send_confirmation

app = FastAPI(title="Micro-Calendly API", docs_url="/docs" if settings.app_env == "development" else None)
Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", "X-CSRF-Token"],
)

@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return response

def slugify(name: str, db: Session) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "usuario"
    slug = base
    i = 2
    while db.scalar(select(User).where(User.slug == slug)):
        slug = f"{base}-{i}"
        i += 1
    return slug

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.post("/api/auth/register")
def register(data: RegisterIn, request: Request, response: Response, db: Session = Depends(get_db)):
    rate_limit(request, 5, 60)
    email = data.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "E-mail já cadastrado")
    user = User(name=data.name.strip(), email=email, password_hash=hash_password(data.password), slug=slugify(data.name, db))
    db.add(user); db.commit(); db.refresh(user)
    set_session(response, user.id)
    return {"id": user.id, "name": user.name, "email": user.email, "slug": user.slug}

@app.post("/api/auth/login")
def login(data: LoginIn, request: Request, response: Response, db: Session = Depends(get_db)):
    rate_limit(request, 5, 60)
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if not user or not verify_password(user.password_hash, data.password):
        raise HTTPException(401, "Credenciais inválidas")
    set_session(response, user.id)
    return {"id": user.id, "name": user.name, "email": user.email, "slug": user.slug}

@app.post("/api/auth/logout")
def logout(response: Response, request: Request):
    require_csrf(request)
    response.delete_cookie(settings.session_cookie_name)
    return {"ok": True}

@app.get("/api/me")
def me(request: Request, db: Session = Depends(get_db)):
    user = db.get(User, get_current_user_id(request))
    return {"id": user.id, "name": user.name, "email": user.email, "slug": user.slug}

@app.get("/api/public/{slug}")
def public_profile(slug: str, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.slug == slug))
    if not user:
        raise HTTPException(404, "Agenda não encontrada")
    return {"name": user.name, "slug": user.slug}

@app.post("/api/public/{slug}/appointments")
def create_appointment(slug: str, data: AppointmentIn, request: Request, db: Session = Depends(get_db)):
    rate_limit(request, 10, 60)
    user = db.scalar(select(User).where(User.slug == slug))
    if not user:
        raise HTTPException(404, "Agenda não encontrada")
    start = data.start_at.replace(tzinfo=None, second=0, microsecond=0)
    if start <= __import__("datetime").datetime.utcnow():
        raise HTTPException(400, "Escolha um horário futuro")
    if start > __import__("datetime").datetime.utcnow() + timedelta(days=90):
        raise HTTPException(400, "A data deve estar dentro dos próximos 90 dias")
    end = start + timedelta(minutes=30)
    conflict = db.scalar(select(Appointment).where(
        Appointment.host_id == user.id,
        Appointment.start_at == start,
        Appointment.status == "confirmed"
    ))
    if conflict:
        raise HTTPException(409, "Esse horário já está reservado")
    appt = Appointment(host_id=user.id, guest_name=data.guest_name.strip(), guest_email=data.guest_email.lower(), start_at=start, end_at=end)
    db.add(appt)
    try:
        db.commit()
        db.refresh(appt)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Esse horário acabou de ser reservado por outra pessoa")
    mail = send_confirmation(appt.guest_name, appt.guest_email, appt.start_at)
    return {"appointment": AppointmentOut.model_validate(appt), "email": mail}

@app.get("/api/appointments", response_model=list[AppointmentOut])
def appointments(request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request)
    return db.scalars(select(Appointment).where(Appointment.host_id == user_id).order_by(Appointment.start_at)).all()

@app.delete("/api/appointments/{appointment_id}")
def cancel_appointment(appointment_id: int, request: Request, db: Session = Depends(get_db)):
    require_csrf(request)
    user_id = get_current_user_id(request)
    appt = db.scalar(select(Appointment).where(Appointment.id == appointment_id, Appointment.host_id == user_id))
    if not appt:
        raise HTTPException(404, "Agendamento não encontrado")
    appt.status = "cancelled"
    db.commit()
    return {"ok": True}
