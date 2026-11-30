from datetime import date

from app.model import Reserva, EstadoReserva


def salas_libres(
    fecha: date,
    hora_inicio: int,
    reservas: list[Reserva],
    salas_validas: list[int],
) -> list[int]:

    # 1. Obtener las salas ocupadas
    salas_ocupadas = {
        reserva.sala_id
        for reserva in reservas
        if reserva.fecha == fecha
        and reserva.hora_inicio == hora_inicio
        and reserva.estado == EstadoReserva.CONFIRMADA
    }

    # 2. Devolver las salas que no están ocupadas
    return [
        sala_id
        for sala_id in salas_validas
        if sala_id not in salas_ocupadas
    ]