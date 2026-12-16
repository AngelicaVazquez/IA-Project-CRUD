
from datetime import date

from app.model import Reserva, EstadoReserva


def salas_libres(
    fecha: date,
    hora_inicio: float,
    reservas: list[Reserva],
    salas_validas: list[int],
) -> list[int]:
    salas_ocupadas = {
        reserva.sala_id
        for reserva in reservas
        if reserva.fecha == fecha
        and reserva.hora_inicio <= hora_inicio < reserva.hora_fin
        and reserva.estado == EstadoReserva.CONFIRMADA
    }

    return [
        sala_id
        for sala_id in salas_validas
        if sala_id not in salas_ocupadas
    ]


def reservas_de_sala(
    reservas: list[Reserva],
    sala_id: int,
    fecha: date,
) -> list[Reserva]:
    return [
        reserva
        for reserva in reservas
        if reserva.sala_id == sala_id
        and reserva.fecha == fecha
        and reserva.estado == EstadoReserva.CONFIRMADA
    ]


def disponibilidad_salas(
    reservas: list[Reserva],
    fecha: date,
    ahora,
    salas_validas: list[int],
) -> list[int]:
    hora_actual = ahora.hour + ahora.minute / 60

    return salas_libres(
        fecha,
        hora_actual,
        reservas,
        salas_validas,
    )
