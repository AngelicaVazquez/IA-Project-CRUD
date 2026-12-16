from dataclasses import dataclass
from datetime import date
from enum import Enum


class EstadoReserva(Enum):
    CONFIRMADA = "confirmed"
    CANCELADA = "cancelled"
    COMPLETADA = "completed"


@dataclass
class Reserva:
    id: str
    sala_id: int
    fecha: date
    hora_inicio: float
    hora_fin: float
    estado: EstadoReserva = EstadoReserva.CONFIRMADA
    usuario_id: str | None = None


@dataclass
class Usuario:
    id: str
    email: str
    nombre: str
    password_hash: str