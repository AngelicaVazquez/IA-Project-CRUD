
from datetime import date, datetime

import pytest

from app.errors import HoraInvalida
from app.service import ServicioReservas


FECHA_FUTURA = date(2099, 12, 10)
AHORA = datetime(2099, 12, 1, 10, 0)
SALAS_VALIDAS = [1, 2, 3, 4, 5]


def crear_servicio():
    return ServicioReservas()


def test_aceptar_inicio_y_fin_en_media_hora():
    servicio = crear_servicio()

    reserva = servicio.crear_reserva(
        1, FECHA_FUTURA, 10.5, 11.5, AHORA, SALAS_VALIDAS
    )

    assert reserva.hora_inicio == 10.5
    assert reserva.hora_fin == 11.5


@pytest.mark.parametrize("hora_inicio", [10.25, 10.75, 11.25])
def test_rechazar_inicio_que_no_sea_hora_o_media_hora(hora_inicio):
    servicio = crear_servicio()

    with pytest.raises(HoraInvalida):
        servicio.crear_reserva(
            1, FECHA_FUTURA, hora_inicio, 12, AHORA, SALAS_VALIDAS
        )


@pytest.mark.parametrize("hora_fin", [10.25, 10.75, 11.25])
def test_rechazar_fin_que_no_sea_hora_o_media_hora(hora_fin):
    servicio = crear_servicio()

    with pytest.raises(HoraInvalida):
        servicio.crear_reserva(
            1, FECHA_FUTURA, 10, hora_fin, AHORA, SALAS_VALIDAS
        )


def test_rechazar_fin_despues_de_las_19():
    servicio = crear_servicio()

    with pytest.raises(HoraInvalida):
        servicio.crear_reserva(
            1, FECHA_FUTURA, 18.5, 19.5, AHORA, SALAS_VALIDAS
        )


def test_aceptar_reserva_que_termina_a_las_19():
    servicio = crear_servicio()

    reserva = servicio.crear_reserva(
        1, FECHA_FUTURA, 18.5, 19, AHORA, SALAS_VALIDAS
    )

    assert reserva.hora_fin == 19


def test_rechazar_modificacion_con_fin_invalido_sin_alterar_reserva():
    servicio = crear_servicio()

    original = servicio.crear_reserva(
        1, FECHA_FUTURA, 10, 11, AHORA, SALAS_VALIDAS
    )

    with pytest.raises(HoraInvalida):
        servicio.modificar_reserva(
            original.id,
            1,
            FECHA_FUTURA,
            10,
            19.5,
            AHORA,
            SALAS_VALIDAS,
        )

    reserva_actual = servicio.obtener_reserva(original.id)

    assert reserva_actual.hora_inicio == 10
    assert reserva_actual.hora_fin == 11
