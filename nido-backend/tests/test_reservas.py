
from datetime import date, datetime

import pytest

from app.service import ServicioReservas
from app.errors import HuecoOcupado, ReservaNoExiste, YaCancelada


AHORA = datetime(2026, 11, 27, 10, 0)
SALAS = [1, 2, 3, 4, 5]


def crear_reserva(servicio, sala=1, fecha=None, inicio=10, fin=11):
    return servicio.crear_reserva(
        sala,
        fecha or date(2026, 11, 28),
        inicio,
        fin,
        AHORA,
        SALAS,
    )


def test_crear_reserva():
    servicio = ServicioReservas()
    reserva = crear_reserva(servicio)

    assert reserva.sala_id == 1
    assert reserva.estado.name == "CONFIRMADA"


def test_hueco_ocupado():
    servicio = ServicioReservas()
    crear_reserva(servicio)

    with pytest.raises(HuecoOcupado):
        crear_reserva(servicio)


def test_cancelar_reserva():
    servicio = ServicioReservas()
    reserva = crear_reserva(servicio)

    servicio.cancelar_reserva(reserva.id)

    assert reserva.estado.name == "CANCELADA"


def test_cancelar_dos_veces():
    servicio = ServicioReservas()
    reserva = crear_reserva(servicio)
    servicio.cancelar_reserva(reserva.id)

    with pytest.raises(YaCancelada):
        servicio.cancelar_reserva(reserva.id)


def test_cancelar_reserva_completada():
    servicio = ServicioReservas()
    reserva = crear_reserva(servicio)
    servicio.completar_reserva(reserva.id)

    with pytest.raises(YaCancelada):
        servicio.cancelar_reserva(reserva.id)

    assert reserva.estado.name == "COMPLETADA"


def test_reserva_no_existe():
    servicio = ServicioReservas()

    with pytest.raises(ReservaNoExiste):
        servicio.cancelar_reserva("999")


def test_listar_reservas_vacio():
    servicio = ServicioReservas()
    assert servicio.listar_reservas() == []


def test_listar_reservas_con_datos():
    servicio = ServicioReservas()
    crear_reserva(servicio, sala=1)
    crear_reserva(servicio, sala=2, inicio=11, fin=12)

    reservas = servicio.listar_reservas()

    assert len(reservas) == 2
    assert reservas[0].sala_id == 1
    assert reservas[1].sala_id == 2


def test_obtener_reserva_existente():
    servicio = ServicioReservas()
    creada = crear_reserva(servicio)

    encontrada = servicio.obtener_reserva(creada.id)

    assert encontrada is creada


def test_obtener_reserva_inexistente():
    servicio = ServicioReservas()

    with pytest.raises(ReservaNoExiste):
        servicio.obtener_reserva("999")


def test_modificar_reserva():
    servicio = ServicioReservas()
    reserva = crear_reserva(servicio)

    modificada = servicio.modificar_reserva(
        reserva.id,
        2,
        date(2026, 11, 29),
        12,
        13,
        AHORA,
        SALAS,
    )

    assert modificada.sala_id == 2
    assert modificada.fecha == date(2026, 11, 29)
    assert modificada.hora_inicio == 12


def test_modificar_reserva_cancelada():
    servicio = ServicioReservas()
    reserva = crear_reserva(servicio)
    servicio.cancelar_reserva(reserva.id)

    with pytest.raises(YaCancelada):
        servicio.modificar_reserva(
            reserva.id, 2, date(2026, 11, 29), 12, 13, AHORA, SALAS
        )


def test_modificar_reserva_completada():
    servicio = ServicioReservas()
    reserva = crear_reserva(servicio)
    servicio.completar_reserva(reserva.id)

    with pytest.raises(YaCancelada):
        servicio.modificar_reserva(
            reserva.id, 2, date(2026, 11, 29), 12, 13, AHORA, SALAS
        )

    assert reserva.sala_id == 1
    assert reserva.hora_inicio == 10
    assert reserva.estado.name == "COMPLETADA"


def test_modificar_a_hueco_ocupado():
    servicio = ServicioReservas()
    crear_reserva(
        servicio, sala=2, fecha=date(2026, 11, 29), inicio=12, fin=13
    )
    reserva = crear_reserva(servicio)

    with pytest.raises(HuecoOcupado):
        servicio.modificar_reserva(
            reserva.id, 2, date(2026, 11, 29), 12, 13, AHORA, SALAS
        )


def test_modificar_reserva_inexistente():
    servicio = ServicioReservas()

    with pytest.raises(ReservaNoExiste):
        servicio.modificar_reserva(
            "999", 1, date(2026, 11, 28), 10, 11, AHORA, SALAS
        )


def test_precio_media_hora():
    servicio = ServicioReservas()
    assert servicio.calcular_precio(10, 10.5) == 7.5


def test_precio_hora():
    servicio = ServicioReservas()
    assert servicio.calcular_precio(10, 11) == 15.0


def test_precio_dos_horas():
    servicio = ServicioReservas()
    assert servicio.calcular_precio(10, 12) == 30.0


def test_precio_duracion_invalida():
    servicio = ServicioReservas()

    with pytest.raises(ValueError):
        servicio.calcular_precio(10, 10)


def test_completar_reserva():
    servicio = ServicioReservas()
    reserva = crear_reserva(servicio)

    completada = servicio.completar_reserva(reserva.id)

    assert completada.estado.name == "COMPLETADA"


def test_completar_reserva_cancelada():
    servicio = ServicioReservas()
    reserva = crear_reserva(servicio)
    servicio.cancelar_reserva(reserva.id)

    with pytest.raises(YaCancelada):
        servicio.completar_reserva(reserva.id)


def test_completar_reserva_dos_veces():
    servicio = ServicioReservas()
    reserva = crear_reserva(servicio)
    servicio.completar_reserva(reserva.id)

    with pytest.raises(YaCancelada):
        servicio.completar_reserva(reserva.id)


def test_ids_correlativos():
    servicio = ServicioReservas()

    primera = crear_reserva(servicio)
    segunda = crear_reserva(
        servicio, sala=2, inicio=11, fin=12
    )

    assert primera.id == "1"
    assert segunda.id == "2"


def test_filtrar_por_sala():
    servicio = ServicioReservas()
    crear_reserva(servicio, sala=1)
    crear_reserva(servicio, sala=2, inicio=11, fin=12)

    resultado = servicio.filtrar_reservas(sala_id=1)

    assert len(resultado) == 1
    assert resultado[0].sala_id == 1


def test_filtrar_por_fecha():
    servicio = ServicioReservas()
    crear_reserva(servicio, fecha=date(2026, 11, 28))
    crear_reserva(
        servicio, sala=2, fecha=date(2026, 11, 29), inicio=11, fin=12
    )

    resultado = servicio.filtrar_reservas(
        fecha=date(2026, 11, 28)
    )

    assert len(resultado) == 1
    assert resultado[0].fecha == date(2026, 11, 28)


def test_filtrar_por_sala_y_fecha():
    servicio = ServicioReservas()
    crear_reserva(servicio, sala=1, fecha=date(2026, 11, 28))
    crear_reserva(
        servicio, sala=1, fecha=date(2026, 11, 29), inicio=11, fin=12
    )

    resultado = servicio.filtrar_reservas(
        sala_id=1, fecha=date(2026, 11, 28)
    )

    assert len(resultado) == 1
    assert resultado[0].fecha == date(2026, 11, 28)


def test_filtrar_sin_resultados():
    servicio = ServicioReservas()
    resultado = servicio.filtrar_reservas(sala_id=99)

    assert resultado == []


def test_crear_reserva_hora_fin_invalida():
    servicio = ServicioReservas()

    with pytest.raises(ValueError):
        crear_reserva(servicio, inicio=10, fin=10)


def test_solapamiento_parcial_inicio_dentro():
    servicio = ServicioReservas()
    crear_reserva(servicio, inicio=10, fin=12)

    with pytest.raises(HuecoOcupado):
        crear_reserva(servicio, inicio=11, fin=13)


def test_solapamiento_parcial_final_dentro():
    servicio = ServicioReservas()
    crear_reserva(servicio, inicio=10, fin=12)

    with pytest.raises(HuecoOcupado):
        crear_reserva(servicio, inicio=9, fin=11)
