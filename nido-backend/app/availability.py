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

def disponibilidad_salas(reservas, fecha, ahora, salas_validas):
    disponibles = []
    hora_actual = ahora.hour

    for sala in salas_validas:
        ocupada = any(
            r.sala_id == sala
            and r.fecha == fecha
            and r.estado == EstadoReserva.CONFIRMADA
            and r.hora_inicio <= hora_actual < r.hora_fin
            for r in reservas
        )
        if not ocupada:
            disponibles.append(sala)

    return disponibles