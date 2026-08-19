from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class AppointmentIn(BaseModel):
    guest_name: str = Field(min_length=2, max_length=80)
    guest_email: EmailStr
    start_at: datetime

class AppointmentOut(BaseModel):
    id: int
    guest_name: str
    guest_email: EmailStr
    start_at: datetime
    end_at: datetime
    status: str
    class Config:
        from_attributes = True
