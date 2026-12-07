import re
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

UserRole = Literal["COORDINADOR", "CPR", "ADMIN"]


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str

    @field_validator("email")
    @classmethod
    def validar_email(cls, value: str) -> str:
        email = value.strip().lower()
        if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is None:
            raise ValueError("Ingresá un email válido")
        return email


class UserResponse(BaseModel):
    id: UUID
    email: str = Field(min_length=3, max_length=254)
    role: UserRole


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
    user: UserResponse


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(min_length=10, max_length=2048)


class SolicitarRecuperacionRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)

    @field_validator("email")
    @classmethod
    def validar_email(cls, value: str) -> str:
        email = value.strip().lower()
        if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is None:
            raise ValueError("Ingresá un email válido")
        return email


class RestablecerContrasenaRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    codigo: str = Field(min_length=4, max_length=64)
    nueva_contrasena: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def validar_email(cls, value: str) -> str:
        email = value.strip().lower()
        if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is None:
            raise ValueError("Ingresá un email válido")
        return email

    @field_validator("codigo")
    @classmethod
    def validar_codigo(cls, value: str) -> str:
        codigo = value.strip().upper()
        if len(codigo) < 4:
            raise ValueError("Ingresá un código de recuperación válido")
        return codigo

    @field_validator("nueva_contrasena")
    @classmethod
    def validar_contrasena(cls, value: str) -> str:
        if not re.search(r"[A-Za-z]", value) or not re.search(r"\d", value):
            raise ValueError(
                "La contraseña debe tener al menos 8 caracteres e incluir letras y números"
            )
        return value


class MensajeAuthResponse(BaseModel):
    mensaje: str

