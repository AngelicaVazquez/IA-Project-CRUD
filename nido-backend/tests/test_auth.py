
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def registrar_y_login(email):
    client.post(
        "/auth/registro",
        json={
            "email": email,
            "nombre": "Test",
            "password": "test12345",
        },
    )

    respuesta = client.post(
        "/auth/token",
        data={
            "username": email,
            "password": "test12345",
        },
    )

    assert respuesta.status_code == 200
    return respuesta.json()["access_token"]


def test_logout_revoca_token():
    token = registrar_y_login("logout@test.com")

    respuesta = client.post(
        "/auth/logout",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert respuesta.status_code == 204

    respuesta_yo = client.get(
        "/auth/yo",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert respuesta_yo.status_code == 401


def test_logout_sin_token():
    respuesta = client.post("/auth/logout")

    assert respuesta.status_code == 401


def test_logout_no_invalida_otros_tokens():
    token1 = registrar_y_login("sesion1@test.com")
    token2 = registrar_y_login("sesion2@test.com")

    client.post(
        "/auth/logout",
        headers={"Authorization": f"Bearer {token1}"},
    )

    respuesta = client.get(
        "/auth/yo",
        headers={"Authorization": f"Bearer {token2}"},
    )

    assert respuesta.status_code == 200
