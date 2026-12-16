
from app.model import Reserva, EstadoReserva
from app.errors import HuecoOcupado, ReservaNoExiste, YaCancelada
from app.rules import validar_reserva, validar_intervalo


PRECIO_POR_HORA = 15.0


class ServicioReservas:

    def __init__(self):
        self._reservas = []
        self._siguiente_id = 1

    def crear_reserva(
        self,
        sala_id,
        fecha,
        hora_inicio,
        hora_fin,
        ahora,
        salas_validas,
        usuario_id=None,
    ):
        validar_reserva(
            sala_id,
            fecha,
            hora_inicio,
            ahora,
            salas_validas,
        )

        validar_intervalo(hora_inicio, hora_fin)

        for reserva in self._reservas:
            if (
                reserva.sala_id == sala_id
                and reserva.fecha == fecha
                and reserva.estado == EstadoReserva.CONFIRMADA
                and hora_inicio < reserva.hora_fin
                and hora_fin > reserva.hora_inicio
            ):
                raise HuecoOcupado(
                    "La sala ya está reservada en ese horario."
                )

        nueva = Reserva(
            id=str(self._siguiente_id),
            sala_id=sala_id,
            fecha=fecha,
            hora_inicio=hora_inicio,
            hora_fin=hora_fin,
            usuario_id=str(usuario_id) if usuario_id is not None else None,
        )

        self._reservas.append(nueva)
        self._siguiente_id += 1

        return nueva

    def cancelar_reserva(self, reserva_id, usuario_id=None):
        reserva = self._buscar(reserva_id, usuario_id)

        if reserva.estado == EstadoReserva.CANCELADA:
            raise YaCancelada("La reserva ya está cancelada.")

        if reserva.estado == EstadoReserva.COMPLETADA:
            raise YaCancelada(
                "No se puede cancelar una reserva completada."
            )

        reserva.estado = EstadoReserva.CANCELADA
        return reserva

    def _buscar(self, reserva_id, usuario_id=None):
        for reserva in self._reservas:
            if reserva.id == reserva_id:
                if usuario_id is not None and str(reserva.usuario_id) != str(usuario_id):
                    raise ReservaNoExiste("La reserva no existe.")
                return reserva

        raise ReservaNoExiste("La reserva no existe.")

    def listar_reservas(self):
        return list(self._reservas)

    def obtener_reserva(self, reserva_id, usuario_id=None):
        return self._buscar(reserva_id, usuario_id)

    def modificar_reserva(
        self,
        reserva_id,
        nueva_sala_id,
        nueva_fecha,
        nueva_hora_inicio,
        nueva_hora_fin,
        ahora,
        salas_validas,
        usuario_id=None,
    ):
        reserva = self._buscar(reserva_id, usuario_id)

        if reserva.estado == EstadoReserva.CANCELADA:
            raise YaCancelada(
                "No se puede modificar una reserva cancelada."
            )

        if reserva.estado == EstadoReserva.COMPLETADA:
            raise YaCancelada(
                "No se puede modificar una reserva completada."
            )

        validar_reserva(
            nueva_sala_id,
            nueva_fecha,
            nueva_hora_inicio,
            ahora,
            salas_validas,
        )

        validar_intervalo(
            nueva_hora_inicio,
            nueva_hora_fin,
        )

        for otra in self._reservas:
            if (
                otra.id != reserva_id
                and otra.sala_id == nueva_sala_id
                and otra.fecha == nueva_fecha
                and otra.estado == EstadoReserva.CONFIRMADA
                and nueva_hora_inicio < otra.hora_fin
                and nueva_hora_fin > otra.hora_inicio
            ):
                raise HuecoOcupado(
                    "La sala ya está reservada en ese horario."
                )

        reserva.sala_id = nueva_sala_id
        reserva.fecha = nueva_fecha
        reserva.hora_inicio = nueva_hora_inicio
        reserva.hora_fin = nueva_hora_fin

        return reserva

    def calcular_precio(self, hora_inicio, hora_fin):
        validar_intervalo(hora_inicio, hora_fin)

        duracion = hora_fin - hora_inicio

        return duracion * PRECIO_POR_HORA

    def completar_reserva(self, reserva_id, usuario_id=None):
        reserva = self._buscar(reserva_id, usuario_id)

        if reserva.estado == EstadoReserva.CANCELADA:
            raise YaCancelada(
                "No se puede completar una reserva cancelada."
            )

        if reserva.estado == EstadoReserva.COMPLETADA:
            raise YaCancelada(
                "La reserva ya está completada."
            )

        reserva.estado = EstadoReserva.COMPLETADA
        return reserva

    def filtrar_reservas(self, sala_id=None, fecha=None, usuario_id=None):
        resultado = []

        for reserva in self._reservas:
            if usuario_id is not None and str(reserva.usuario_id) != str(usuario_id):
                continue
            if sala_id is not None and reserva.sala_id != sala_id:
                continue

            if fecha is not None and reserva.fecha != fecha:
                continue

            resultado.append(reserva)

        return resultado
