from datetime import date

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.model import EstadoReserva


# AUTENTICACIÓN

class RegistroIn(BaseModel):
    email: EmailStr
    nombre: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8)


class UsuarioOut(BaseModel):
    id: str
    email: EmailStr
    nombre: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


# RESERVAS

class ReservaIn(BaseModel):
    sala_id: int = Field(gt=0)
    fecha: date
    hora_inicio: float = Field(ge=8, le=19)
    hora_fin: float = Field(ge=8, le=19)


class ReservaOut(ReservaIn):
    model_config = ConfigDict(from_attributes=True)

    id: str
    estado: EstadoReserva


class ReservaUpdateIn(BaseModel):
    sala_id: int | None = Field(default=None, gt=0)
    fecha: date | None = None
    hora_inicio: float | None = Field(default=None, ge=8, le=19)
    hora_fin: float | None = Field(default=None, ge=8, le=19)


# PRECIOS

class PrecioIn(BaseModel):
    hora_inicio: float
    hora_fin: float


class PrecioOut(BaseModel):
    precio: float