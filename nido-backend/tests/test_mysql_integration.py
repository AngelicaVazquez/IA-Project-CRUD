import os
from datetime import date
from uuid import uuid4

import pymysql
import pytest
from fastapi.testclient import TestClient

import app.main as main
from app.persistence import ServicioReservasMySQL


@pytest.mark.skipif(
    not os.getenv("MYSQL_INTEGRATION_TEST"),
    reason="Set MYSQL_INTEGRATION_TEST=1 to test against an initialized MySQL database",
)
def test_mysql_reservation_lifecycle(monkeypatch):
    monkeypatch.setattr(main, "servicio", ServicioReservasMySQL())

    fecha = date.fromordinal(
        date(2200, 1, 1).toordinal() + uuid4().int % 30000
    )

    datos = {
        "sala_id": 1,
        "fecha": fecha.isoformat(),
        "hora_inicio": 10.5,
        "hora_fin": 11.5,
    }

    reserva_id = None

    try:
        with TestClient(main.app) as client:

            # Registrar usuario de prueba.
            email = f"mysql-{uuid4().hex}@test.com"

            registro = client.post(
                "/auth/registro",
                json={
                    "email": email,
                    "nombre": "Test MySQL",
                    "password": "test12345",
                },
            )

            assert registro.status_code in (200, 201), registro.text

            # Iniciar sesión.
            login = client.post(
                "/auth/token",
                data={
                    "username": email,
                    "password": "test12345",
                },
            )

            assert login.status_code == 200, login.text

            headers = {
                "Authorization": f"Bearer {login.json()['access_token']}"
            }

            # Crear reserva.
            created = client.post(
                "/reservas",
                json=datos,
                headers=headers,
            )

            assert created.status_code == 201, created.text

            reserva_id = created.json()["id"]

            # Comprobar persistencia en MySQL.
            monkeypatch.setattr(
                main,
                "servicio",
                ServicioReservasMySQL(),
            )

            recuperada = client.get(
                f"/reservas/{reserva_id}",
                headers=headers,
            )

            assert recuperada.status_code == 200
            assert recuperada.json() == created.json()

            # Comprobar que no permite duplicados.
            duplicada = client.post(
                "/reservas",
                json=datos,
                headers=headers,
            )

            assert duplicada.status_code == 409

            # Modificar reserva.
            updated = client.patch(
                f"/reservas/{reserva_id}",
                json={"hora_fin": 12},
                headers=headers,
            )

            assert updated.status_code == 200
            assert updated.json()["hora_fin"] == 12

            # Cancelar reserva.
            deleted = client.delete(
                f"/reservas/{reserva_id}",
                headers=headers,
            )

            assert deleted.status_code == 204

            # Verificar cancelación.
            cancelled = client.get(
                f"/reservas/{reserva_id}",
                headers=headers,
            )

            assert cancelled.status_code == 200
            assert cancelled.json()["estado"] == "cancelled"

            # Verificar disponibilidad.
            disponibles = client.get(
                "/salas-libres",
                params={
                    "fecha": fecha.isoformat(),
                    "hora": 11,
                },
                headers=headers,
            )

            assert disponibles.status_code == 200
            assert 1 in disponibles.json()

    finally:
        # Limpiar la reserva creada durante la prueba.
        if reserva_id is not None:
            connection = pymysql.connect(
                host=os.getenv("MYSQL_HOST", "127.0.0.1"),
                port=int(os.getenv("MYSQL_PORT", "3307")),
                user=os.getenv("MYSQL_USER", "root"),
                password=os.getenv("MYSQL_PASSWORD", "nido_123"),
                database=os.getenv("MYSQL_DATABASE", "nido_db"),
            )

            try:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "DELETE FROM reservations WHERE id_reservation=%s",
                        (reserva_id,),
                    )

                connection.commit()

            finally:
                connection.close()
