from datetime import date
from pydantic import BaseModel, Field, ConfigDict
from app.model import EstadoReserva


class ReservaIn(BaseModel):
    sala_id: int = Field(gt=0)
    fecha: date
    hora_inicio: int = Field(ge=8, le=19)
    hora_fin: int = Field(ge=9, le=24)


class ReservaOut(ReservaIn):
    model_config = ConfigDict(from_attributes=True)
    id: str
    estado: EstadoReserva


class ReservaUpdateIn(BaseModel):
    sala_id: int | None = Field(default=None, gt=0)
    fecha: date | None = None
    hora_inicio: int | None = Field(default=None, ge=8, le=19)
    hora_fin: int | None = Field(default=None, ge=9, le=24)


class PrecioIn(BaseModel):
    hora_inicio: float
    hora_fin: float


class PrecioOut(BaseModel):
    precio: float