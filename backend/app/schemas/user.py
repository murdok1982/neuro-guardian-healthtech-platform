import re
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator
from typing import Optional, Self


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
    model_config = ConfigDict(from_attributes=True)

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenData(BaseModel):
    id: str
    email: Optional[str] = None
    type: Optional[str] = None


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

    @model_validator(mode="after")
    def check_email_not_password(self) -> Self:
        if self.password and self.email:
            if self.password.lower().startswith(self.email.split("@")[0].lower()):
                raise ValueError("La contraseña no debe contener el email")
        return self


class CaregiverInfo(BaseModel):
    full_name: str
    phone_number: Optional[str] = None
