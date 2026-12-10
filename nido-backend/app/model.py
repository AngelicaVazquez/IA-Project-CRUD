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
    hora_inicio: int
    hora_fin: int
    estado: EstadoReserva = EstadoReserva.CONFIRMADA

@dataclass
class Usuario:
    id: str
    email: str
    nombre: str
    password_hash: str