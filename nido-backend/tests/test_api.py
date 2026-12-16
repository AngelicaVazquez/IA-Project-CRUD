from fastapi.testclient import TestClient
import pytest

import app.main as main
from app.service import ServicioReservas
from app.model import Usuario


FECHA_FUTURA = "2099-12-10"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(main, "servicio", ServicioReservas())

    usuario_prueba = Usuario(
        id="test-user",
        email="test@nido.local",
        nombre="Usuario de pruebas",
        password_hash="test-hash",
    )

    main.app.dependency_overrides[main.usuario_actual] = (
        lambda: usuario_prueba
    )

    with TestClient(main.app) as test_client:
        yield test_client

    main.app.dependency_overrides.clear()


def crear_reserva(client, hora_inicio, hora_fin):
    return client.post(
        "/reservas",
        json={
            "sala_id": 1,
            "fecha": FECHA_FUTURA,
            "hora_inicio": hora_inicio,
            "hora_fin": hora_fin,
        },
    )


def test_crear_reserva_media_hora(client):
    respuesta = crear_reserva(client, 10.5, 11.5)

    assert respuesta.status_code == 201
    assert respuesta.json()["hora_inicio"] == 10.5
    assert respuesta.json()["hora_fin"] == 11.5


def test_rechazar_reserva_con_fin_fuera_de_horario(client):
    respuesta = crear_reserva(client, 18, 19.5)

    assert respuesta.status_code == 422


def test_rechazar_reserva_con_fin_anterior_al_inicio(client):
    respuesta = crear_reserva(client, 12, 11)

    assert respuesta.status_code == 422


def test_rechazar_reserva_solapada(client):
    primera = crear_reserva(client, 10, 12)
    segunda = crear_reserva(client, 11, 13)

    assert primera.status_code == 201
    assert segunda.status_code == 409


def test_permitir_reservas_consecutivas(client):
    primera = crear_reserva(client, 10, 12)
    segunda = crear_reserva(client, 12, 14)

    assert primera.status_code == 201
    assert segunda.status_code == 201


def test_disponibilidad_detecta_reserva_en_media_hora(client):
    reserva = crear_reserva(client, 10, 11)

    assert reserva.status_code == 201

    respuesta = client.get(
        "/salas-libres",
        params={
            "fecha": FECHA_FUTURA,
            "hora": 10.5,
        },
    )

    assert respuesta.status_code == 200
    assert 1 not in respuesta.json()


def test_disponibilidad_libera_sala_al_terminar_reserva(client):
    reserva = crear_reserva(client, 10, 11)

    assert reserva.status_code == 201

    respuesta = client.get(
        "/salas-libres",
        params={
            "fecha": FECHA_FUTURA,
            "hora": 11,
        },
    )

    assert respuesta.status_code == 200
    assert 1 in respuesta.json()


def calcular_precio(client, hora_inicio, hora_fin):
    return client.post(
        "/precios",
        json={
            "hora_inicio": hora_inicio,
            "hora_fin": hora_fin,
        },
    )


def test_precio_media_hora_http(client):
    respuesta = calcular_precio(client, 10, 10.5)

    assert respuesta.status_code == 200
    assert respuesta.json()["precio"] == 7.5


def test_precio_una_hora_http(client):
    respuesta = calcular_precio(client, 10, 11)

    assert respuesta.status_code == 200
    assert respuesta.json()["precio"] == 15.0


@pytest.mark.parametrize(
    ("hora_inicio", "hora_fin"),
    [
        (7.5, 8),
        (18.5, 19.5),
        (19, 19.5),
    ],
)
def test_rechazar_precio_fuera_del_horario(
    client, hora_inicio, hora_fin
):
    respuesta = calcular_precio(client, hora_inicio, hora_fin)

    assert respuesta.status_code == 422


@pytest.mark.parametrize(
    ("hora_inicio", "hora_fin"),
    [
        (10.25, 11),
        (10, 10.75),
    ],
)
def test_rechazar_precio_con_intervalos_no_validos(
    client, hora_inicio, hora_fin
):
    respuesta = calcular_precio(client, hora_inicio, hora_fin)

    assert respuesta.status_code == 422


@pytest.mark.parametrize(
    ("hora_inicio", "hora_fin"),
    [
        (10, 10),
        (11, 10),
    ],
)
def test_rechazar_precio_con_duracion_no_valida(
    client, hora_inicio, hora_fin
):
    respuesta = calcular_precio(client, hora_inicio, hora_fin)

    assert respuesta.status_code == 422


@pytest.mark.parametrize(
    "hora",
    [10.25, 10.75, 8.25, 18.75],
)
def test_rechazar_disponibilidad_en_cuartos_de_hora(client, hora):
    respuesta = client.get(
        "/salas-libres",
        params={
            "fecha": FECHA_FUTURA,
            "hora": hora,
        },
    )

    assert respuesta.status_code == 422


def test_aceptar_disponibilidad_en_media_hora(client):
    respuesta = client.get(
        "/salas-libres",
        params={
            "fecha": FECHA_FUTURA,
            "hora": 10.5,
        },
    )

    assert respuesta.status_code == 200


def test_reservas_requieren_autenticacion(client):
    main.app.dependency_overrides.clear()

    respuesta = client.get("/reservas")

    assert respuesta.status_code == 401

def test_un_usuario_no_puede_acceder_a_reservas_de_otro_usuario(client):
    creada = crear_reserva(client, 10, 11)
    assert creada.status_code == 201
    reserva_id = creada.json()["id"]

    otro_usuario = Usuario(
        id="otro-user",
        email="otro@nido.local",
        nombre="Otro usuario",
        password_hash="test-hash",
    )
    main.app.dependency_overrides[main.usuario_actual] = lambda: otro_usuario

    assert client.get("/reservas").json() == []
    assert client.get(f"/reservas/{reserva_id}").status_code == 404
    assert client.patch(
        f"/reservas/{reserva_id}",
        json={"hora_fin": 12},
    ).status_code == 404
    assert client.delete(f"/reservas/{reserva_id}").status_code == 404

    propietario = Usuario(
        id="test-user",
        email="test@nido.local",
        nombre="Usuario de pruebas",
        password_hash="test-hash",
    )
    main.app.dependency_overrides[main.usuario_actual] = lambda: propietario
    assert client.get(f"/reservas/{reserva_id}").status_code == 200

def test_disponibilidad_publica_considera_reservas_de_cualquier_usuario(client):
    reserva = crear_reserva(client, 10, 11)
    assert reserva.status_code == 201

    # La consulta de disponibilidad es pÃºblica y debe reflejar la ocupaciÃ³n global.
    main.app.dependency_overrides.clear()
    respuesta = client.get(
        "/salas-libres",
        params={"fecha": FECHA_FUTURA, "hora": 10.5},
    )

    assert respuesta.status_code == 200
    assert 1 not in respuesta.json()
