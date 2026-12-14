from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class ContactIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=7, max_length=30)
    email: Optional[EmailStr] = None
    fcm_token: Optional[str] = None
    consented: bool = False

class GroupIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    contact_ids: list[int] = []

class SosIn(BaseModel):
    message: str = Field(min_length=3, max_length=2000)
    category: str = "general"
    contact_ids: list[int] = Field(min_length=1, max_length=100)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    send_sms: bool = False
    place_call: bool = False

class AckIn(BaseModel):
    contact_id: int
