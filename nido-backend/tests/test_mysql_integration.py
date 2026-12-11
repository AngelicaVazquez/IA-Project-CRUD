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
    fecha = date.fromordinal(date(2200, 1, 1).toordinal() + uuid4().int % 30000)
    datos = {"sala_id": 1, "fecha": fecha.isoformat(),
             "hora_inicio": 10.5, "hora_fin": 11.5}
    reserva_id = None
    try:
        with TestClient(main.app) as client:
            created = client.post("/reservas", json=datos)
            assert created.status_code == 201, created.text
            reserva_id = created.json()["id"]
            # A new service instance must read the stored entity, not process memory.
            monkeypatch.setattr(main, "servicio", ServicioReservasMySQL())
            assert client.get(f"/reservas/{reserva_id}").json() == created.json()
            assert client.post("/reservas", json=datos).status_code == 409
            updated = client.patch(f"/reservas/{reserva_id}", json={"hora_fin": 12})
            assert updated.status_code == 200
            assert updated.json()["hora_fin"] == 12
            assert client.delete(f"/reservas/{reserva_id}").status_code == 204
            assert client.get(f"/reservas/{reserva_id}").json()["estado"] == "cancelled"
            assert 1 in client.get("/salas-libres", params={"fecha": fecha.isoformat(), "hora": 11}).json()
    finally:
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
                    cursor.execute("DELETE FROM reservations WHERE id_reservation=%s", (reserva_id,))
                connection.commit()
            finally:
                connection.close()