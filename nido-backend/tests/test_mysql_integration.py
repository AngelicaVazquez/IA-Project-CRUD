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
    email = f"mysql-{uuid4().hex}@test.com"
    email_otro = f"mysql-other-{uuid4().hex}@test.com"

    try:
        with TestClient(main.app) as client:

            # Registrar usuario de prueba.
            registro = client.post(
                "/auth/registro",
                json={
                    "email": email,
                    "nombre": "Test MySQL",
                    "password": "test12345",
                },
            )

            assert registro.status_code in (200, 201), registro.text

            # Iniciar sesiÃ³n.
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

            # Registrar un segundo usuario para comprobar aislamiento.
            registro_otro = client.post(
                "/auth/registro",
                json={
                    "email": email_otro,
                    "nombre": "Otro usuario",
                    "password": "test12345",
                },
            )
            assert registro_otro.status_code in (200, 201), registro_otro.text
            login_otro = client.post(
                "/auth/token",
                data={"username": email_otro, "password": "test12345"},
            )
            assert login_otro.status_code == 200, login_otro.text
            headers_otro = {
                "Authorization": f"Bearer {login_otro.json()['access_token']}"
            }

            # Crear reserva.
            created = client.post(
                "/reservas",
                json=datos,
                headers=headers,
            )

            assert created.status_code == 201, created.text

            reserva_id = created.json()["id"]

            # El segundo usuario no puede consultar, modificar ni cancelar la reserva ajena.
            ajena = client.get(f"/reservas/{reserva_id}", headers=headers_otro)
            assert ajena.status_code == 404

            ajena_modificacion = client.patch(
                f"/reservas/{reserva_id}",
                json={"hora_fin": 13},
                headers=headers_otro,
            )
            assert ajena_modificacion.status_code == 404

            ajena_cancelacion = client.delete(
                f"/reservas/{reserva_id}",
                headers=headers_otro,
            )
            assert ajena_cancelacion.status_code == 404

            listado_otro = client.get("/reservas", headers=headers_otro)
            assert listado_otro.status_code == 200
            assert all(
                str(item["id"]) != str(reserva_id)
                for item in listado_otro.json()
            )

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

            # Verificar cancelaciÃ³n.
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
        connection = pymysql.connect(
            host=os.getenv("MYSQL_HOST", "127.0.0.1"),
            port=int(os.getenv("MYSQL_PORT", "3307")),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", "nido_123"),
            database=os.getenv("MYSQL_DATABASE", "nido_db"),
        )
        try:
            with connection.cursor() as cursor:
                if reserva_id is not None:
                    cursor.execute(
                        "DELETE FROM reservations WHERE id_reservation=%s",
                        (reserva_id,),
                    )
                cursor.execute(
                    "DELETE FROM users WHERE email IN (%s, %s)",
                    (email, email_otro),
                )
            connection.commit()
        finally:
            connection.close()
