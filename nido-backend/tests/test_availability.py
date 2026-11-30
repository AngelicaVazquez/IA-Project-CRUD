from datetime import date

from app.availability import salas_libres
from app.model import Reserva, EstadoReserva


FECHA = date(2026, 12, 1)
SALAS_VALIDAS = [1, 2, 3, 4, 5]


def test_sin_reservas():
    resultado = salas_libres(FECHA, 10, [], SALAS_VALIDAS)

    assert resultado == [1, 2, 3, 4, 5]


def test_reserva_confirmada():
    reservas = [
        Reserva(id="1", sala_id=2, fecha=FECHA, hora_inicio=10)
    ]

    resultado = salas_libres(FECHA, 10, reservas, SALAS_VALIDAS)

    assert resultado == [1, 3, 4, 5]


def test_reserva_cancelada():
    reserva = Reserva(
        id="1",
        sala_id=2,
        fecha=FECHA,
        hora_inicio=10,
        estado=EstadoReserva.CANCELADA,
    )

    resultado = salas_libres(FECHA, 10, [reserva], SALAS_VALIDAS)

    assert resultado == [1, 2, 3, 4, 5]


def test_reserva_otra_hora():
    reservas = [
        Reserva(id="1", sala_id=2, fecha=FECHA, hora_inicio=12)
    ]

    resultado = salas_libres(FECHA, 10, reservas, SALAS_VALIDAS)

    assert resultado == [1, 2, 3, 4, 5]


def test_reserva_otra_fecha():
    reservas = [
        Reserva(
            id="1",
            sala_id=2,
            fecha=date(2026, 12, 2),
            hora_inicio=10,
        )
    ]

    resultado = salas_libres(FECHA, 10, reservas, SALAS_VALIDAS)

    assert resultado == [1, 2, 3, 4, 5]


def test_todas_las_salas_ocupadas():
    reservas = [
        Reserva(
            id=str(sala),
            sala_id=sala,
            fecha=FECHA,
            hora_inicio=10,
        )
        for sala in SALAS_VALIDAS
    ]

    resultado = salas_libres(FECHA, 10, reservas, SALAS_VALIDAS)

    assert resultado == []


def test_se_mantiene_el_orden():
    salas = [5, 3, 1, 4, 2]

    resultado = salas_libres(FECHA, 10, [], salas)

    assert resultado == [5, 3, 1, 4, 2]