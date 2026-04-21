import re
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from typing import Optional


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=10, max_length=2048)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    full_name: str
    is_caregiver: bool
    phone_number: Optional[str] = None


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenData(BaseModel):
    email: Optional[str] = None


class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    is_caregiver: bool = False


class UserCreate(UserBase):
    password: str

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        if not re.search(r"[A-Z]", v):
            raise ValueError("La contraseña debe contener al menos una letra mayúscula")
        if not re.search(r"[0-9]", v):
            raise ValueError("La contraseña debe contener al menos un número")
        if not re.search(r"[^A-Za-z0-9]", v):
            raise ValueError("La contraseña debe contener al menos un carácter especial (!@#$%...)")
        return v

    @field_validator("full_name")
    @classmethod
    def full_name_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("El nombre completo no puede estar vacío")
        if len(v) > 100:
            raise ValueError("El nombre completo no puede superar 100 caracteres")
        return v


class UserInDBBase(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    is_active: bool


class User(UserInDBBase):
    pass


class CaregiverInfo(BaseModel):
    full_name: str
    phone_number: Optional[str] = None
