from datetime import date
from pydantic import BaseModel, EmainStr
from app.model import EstadoReserva


class UsuarioRegistro(BaseModel):
    email: EmailStr
    nombre: str
    password: str


class UsuarioLogin(BaseModel):
    email: EmailStr
    password: str


class TokenRespuesta(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ReservaCrear(BaseModel):
    sala_id: int
    fecha: date
    hora_inicio: int
    hora_fin: int


class ReservaActualizar(BaseModel):
    fecha: date | None = None
    hora_inicio: int | None = None
    hora_fin: int | None = None


class ReservaRespuesta(BaseModel):
    id: str
    sala_id: int
    usuario_id: str
    fecha: date
    hora_inicio: int
    hora_fin: int
    estado: str