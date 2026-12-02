from datetime import date
from pydantic import BaseModel
from app.model import EstadoReserva


class ReservaIn(BaseModel):
    sala_id: int
    fecha: date
    hora_inicio: int


class ReservaOut(BaseModel):
    id: str
    sala_id: int
    fecha: date
    hora_inicio: int
    estado: EstadoReserva


class ReservaUpdateIn(BaseModel):
    sala_id: int
    fecha: date
    hora_inicio: int


class PrecioIn(BaseModel):
    hora_inicio: float
    hora_fin: float


class PrecioOut(BaseModel):
    precio: float