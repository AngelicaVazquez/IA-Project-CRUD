
from datetime import date, datetime

import pytest

from app.errors import FechaPasada, HoraInvalida, SalaInvalida
from app.rules import validar_reserva


AHORA = datetime(2026, 11, 27, 10, 0)
SALAS_VALIDAS = [1, 2, 3, 4, 5]


def test_reserva_valida():
    validar_reserva(1, date(2026, 11, 28), 12, AHORA, SALAS_VALIDAS)


def test_reserva_valida_media_hora():
    validar_reserva(1, date(2026, 11, 28), 10.5, AHORA, SALAS_VALIDAS)


@pytest.mark.parametrize("hora", [7, 7.5, 20, 19.5])
def test_hora_fuera_de_rango(hora):
    with pytest.raises(HoraInvalida):
        validar_reserva(1, date(2026, 11, 28), hora, AHORA, SALAS_VALIDAS)


@pytest.mark.parametrize("hora", [8, 8.5, 10.5, 19])
def test_limites_y_horarios_validos(hora):
    validar_reserva(1, date(2026, 11, 28), hora, AHORA, SALAS_VALIDAS)


def test_sala_invalida():
    with pytest.raises(SalaInvalida):
        validar_reserva(99, date(2026, 11, 28), 12, AHORA, SALAS_VALIDAS)


def test_fecha_ayer():
    with pytest.raises(FechaPasada):
        validar_reserva(1, date(2026, 11, 26), 12, AHORA, SALAS_VALIDAS)


def test_hora_pasada_hoy():
    with pytest.raises(FechaPasada):
        validar_reserva(1, date(2026, 11, 27), 9, AHORA, SALAS_VALIDAS)


def test_hora_futura_hoy():
    validar_reserva(1, date(2026, 11, 27), 11, AHORA, SALAS_VALIDAS)


def test_media_hora_pasada_hoy():
    with pytest.raises(FechaPasada):
        validar_reserva(1, date(2026, 11, 27), 9.5, AHORA, SALAS_VALIDAS)


def test_media_hora_futura_hoy():
    validar_reserva(1, date(2026, 11, 27), 10.5, AHORA, SALAS_VALIDAS)
