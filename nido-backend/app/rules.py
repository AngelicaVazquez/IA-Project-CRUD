
import math
from datetime import date, datetime, time

from app.errors import HoraInvalida, SalaInvalida, FechaPasada


HORA_APERTURA = 8
HORA_CIERRE = 19
MINUTOS_INTERVALO = 30
TOLERANCIA = 1e-9


def validar_hora_reserva(hora: float) -> None:
    """Comprueba que una hora esté dentro del horario y en intervalos de 30 minutos."""

    if not isinstance(hora, (int, float)) or not math.isfinite(hora):
        raise HoraInvalida("La hora indicada no es válida.")

    if not HORA_APERTURA <= hora <= HORA_CIERRE:
        raise HoraInvalida(
            "La hora debe estar entre las 8:00 y las 19:00."
        )

    minutos_totales = hora * 60

    if abs(minutos_totales / MINUTOS_INTERVALO -
           round(minutos_totales / MINUTOS_INTERVALO)) > TOLERANCIA:
        raise HoraInvalida(
            "Las reservas deben comenzar y terminar en horas "
            "en punto o medias horas."
        )


def validar_intervalo(hora_inicio: float, hora_fin: float) -> None:
    """Valida las horas de inicio y fin de una reserva."""

    validar_hora_reserva(hora_inicio)
    validar_hora_reserva(hora_fin)

    if hora_fin <= hora_inicio:
        raise ValueError(
            "La hora de fin debe ser posterior a la de inicio."
        )


def validar_reserva(
    sala_id: int,
    fecha: date,
    hora_inicio: float,
    ahora: datetime,
    salas_validas: list[int],
) -> None:
    # Validar la hora de inicio.
    validar_hora_reserva(hora_inicio)

    # Validar que la sala existe.
    if sala_id not in salas_validas:
        raise SalaInvalida("La sala indicada no es válida.")

    # Convertir la hora decimal en horas y minutos.
    horas = int(hora_inicio)
    minutos = round((hora_inicio - horas) * 60)

    fecha_reserva = datetime.combine(
        fecha,
        time(hour=horas, minute=minutos),
    )

    # Impedir reservas en el pasado.
    if fecha_reserva <= ahora:
        raise FechaPasada(
            "No se puede reservar en una fecha u hora pasada."
        )
