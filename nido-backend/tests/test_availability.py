from datetime import date, datetime
from app.model import Reserva, EstadoReserva
from app.availability import disponibilidad_salas


FECHA = date(2026, 12, 1)
AHORA = datetime(2026, 11, 30, 10, 0)
SALAS_VALIDAS = [1, 2, 3, 4, 5]


def test_reserva_confirmada():
    reservas = [
        Reserva(id="1", sala_id=2, fecha=FECHA, hora_inicio=10, hora_fin=11)
    ]
    resultado = disponibilidad_salas(reservas, FECHA, AHORA, SALAS_VALIDAS)
    assert 2 not in resultado
    assert 1 in resultado
    assert 3 in resultado


def test_reserva_cancelada():
    reserva = Reserva(
        id="1",
        sala_id=2,
        fecha=FECHA,
        hora_inicio=10,
        hora_fin=11,
        estado=EstadoReserva.CANCELADA,
    )
    resultado = disponibilidad_salas([reserva], FECHA, AHORA, SALAS_VALIDAS)
    assert 2 in resultado


def test_reserva_otra_hora():
    reservas = [
        Reserva(id="1", sala_id=2, fecha=FECHA, hora_inicio=12, hora_fin=13)
    ]
    resultado = disponibilidad_salas(reservas, FECHA, AHORA, SALAS_VALIDAS)
    assert 2 in resultado


def test_reserva_otra_fecha():
    reservas = [
        Reserva(
            id="1",
            sala_id=2,
            fecha=date(2026, 12, 2),
            hora_inicio=10,
            hora_fin=11,
        )
    ]
    resultado = disponibilidad_salas(reservas, FECHA, AHORA, SALAS_VALIDAS)
    assert 2 in resultado


def test_todas_las_salas_ocupadas():
    reservas = [
        Reserva(
            id=str(sala),
            sala_id=sala,
            fecha=FECHA,
            hora_inicio=10,
            hora_fin=11,
        )
        for sala in SALAS_VALIDAS
    ]
    resultado = disponibilidad_salas(reservas, FECHA, AHORA, SALAS_VALIDAS)
    assert resultado == []