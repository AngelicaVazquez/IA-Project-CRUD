
from datetime import date, datetime, time

from app.errors import HoraInvalida, SalaInvalida, FechaPasada


def validar_reserva(
    sala_id: int,
    fecha: date,
    hora_inicio: int,
    ahora: datetime,
    salas_validas: list[int],
) -> None:

    # 1. Validar horario permitido
    if not 8 <= hora_inicio <= 19:
        raise HoraInvalida("La hora debe estar entre las 8 y las 19.")

    # 2. Validar que la sala existe
    if sala_id not in salas_validas:
        raise SalaInvalida("La sala indicada no es válida.")

    # 3. Validar que la reserva no esté en el pasado
    fecha_reserva = datetime.combine(fecha, time(hour=hora_inicio))

    if fecha_reserva <= ahora:
        raise FechaPasada("No se puede reservar en una fecha u hora pasada.")
