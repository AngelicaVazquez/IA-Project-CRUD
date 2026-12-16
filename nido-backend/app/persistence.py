from contextlib import contextmanager
from datetime import timedelta

import pymysql
from fastapi import HTTPException

from app.database import get_db
from app.model import EstadoReserva, Reserva
from app.service import ServicioReservas


def _hora(value):
    return value.total_seconds() / 3600


def _tiempo(value):
    return timedelta(minutes=round(value * 60))


class ServicioReservasMySQL:
    """Persistencia MySQL; las operaciones de usuario quedan aisladas por propietario."""

    @contextmanager
    def _sesion(self, escritura=False):
        conexion = get_db()
        connection = next(conexion)
        try:
            with connection.cursor() as cursor:
                if escritura:
                    cursor.execute("SELECT id_room FROM rooms ORDER BY id_room FOR UPDATE")
                    cursor.fetchall()
                cursor.execute(
                    "SELECT id_reservation, id_room, date, start_time, end_time, status, user_id "
                    "FROM reservations ORDER BY id_reservation"
                )
                servicio = ServicioReservas()
                servicio._reservas = [
                    Reserva(
                        str(row[0]), row[1], row[2], _hora(row[3]),
                        _hora(row[4]), EstadoReserva(row[5]),
                        str(row[6]) if row[6] is not None else None,
                    )
                    for row in cursor.fetchall()
                ]
                yield servicio, cursor, connection
                if escritura:
                    connection.commit()
        except pymysql.MySQLError as exc:
            connection.rollback()
            raise HTTPException(status_code=503, detail="Database unavailable") from exc
        except Exception:
            connection.rollback()
            raise
        finally:
            conexion.close()

    def crear_reserva(self, *args, usuario_id=None):
        with self._sesion(escritura=True) as (servicio, cursor, _):
            reserva = servicio.crear_reserva(*args, usuario_id=usuario_id)
            cursor.execute(
                "INSERT INTO reservations "
                "(id_room, date, start_time, end_time, status, user_id) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (reserva.sala_id, reserva.fecha, _tiempo(reserva.hora_inicio),
                 _tiempo(reserva.hora_fin), reserva.estado.value, usuario_id),
            )
            reserva.id = str(cursor.lastrowid)
            return reserva

    def _actualizar(self, metodo, *args, usuario_id=None):
        with self._sesion(escritura=True) as (servicio, cursor, _):
            reserva = getattr(servicio, metodo)(*args, usuario_id=usuario_id)
            cursor.execute(
                "UPDATE reservations SET id_room=%s, date=%s, start_time=%s, "
                "end_time=%s, status=%s WHERE id_reservation=%s AND user_id=%s",
                (reserva.sala_id, reserva.fecha, _tiempo(reserva.hora_inicio),
                 _tiempo(reserva.hora_fin), reserva.estado.value, reserva.id, usuario_id),
            )
            return reserva

    def modificar_reserva(self, *args, usuario_id=None):
        return self._actualizar("modificar_reserva", *args, usuario_id=usuario_id)

    def cancelar_reserva(self, *args, usuario_id=None):
        return self._actualizar("cancelar_reserva", *args, usuario_id=usuario_id)

    def completar_reserva(self, *args, usuario_id=None):
        return self._actualizar("completar_reserva", *args, usuario_id=usuario_id)

    def listar_reservas(self, usuario_id=None):
        with self._sesion() as (servicio, _, _):
            return servicio.filtrar_reservas(usuario_id=usuario_id)

    def obtener_reserva(self, reserva_id, usuario_id=None):
        with self._sesion() as (servicio, _, _):
            return servicio.obtener_reserva(reserva_id, usuario_id)

    def filtrar_reservas(self, sala_id=None, fecha=None, usuario_id=None):
        with self._sesion() as (servicio, _, _):
            return servicio.filtrar_reservas(sala_id, fecha, usuario_id)

    def calcular_precio(self, hora_inicio, hora_fin):
        return ServicioReservas().calcular_precio(hora_inicio, hora_fin)
