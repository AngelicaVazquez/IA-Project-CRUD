from datetime import date, datetime
from app.model import Reserva, EstadoReserva
from app.errors import HuecoOcupado, ReservaNoExiste, YaCancelada
from app.rules import validar_reserva

PRECIOS = {
    "media_hora": 10.0,
    "hora": 15.0,
    "dia": 50.0,
}

class ServicioReservas:
    def __init__(self):
        self._reservas = []

    def crear_reserva(self, sala_id, fecha, hora_inicio, hora_fin, ahora, salas_validas):
        validar_reserva(sala_id, fecha, hora_inicio, ahora, salas_validas)

        if hora_fin <= hora_inicio:
            raise ValueError("La hora de fin debe ser posterior a la de inicio.")
        for r in self._reservas:
            if (r.sala_id == sala_id
                    and r.fecha == fecha
                    and r.estado == EstadoReserva.CONFIRMADA
                    and hora_inicio < r.hora_fin
                    and hora_fin > r.hora_inicio):
                raise HuecoOcupado("La sala ya está reservada en ese horario.")

        nueva = Reserva(
            id=str(len(self._reservas) + 1),
            sala_id=sala_id,
            fecha=fecha,
            hora_inicio=hora_inicio,
            hora_fin=hora_fin,
        )
        self._reservas.append(nueva)
        return nueva

    def cancelar_reserva(self, reserva_id):
        reserva = self._buscar(reserva_id)
        if reserva.estado == EstadoReserva.CANCELADA:
            raise YaCancelada("La reserva ya está cancelada.")
        reserva.estado = EstadoReserva.CANCELADA
        return reserva

    def _buscar(self, reserva_id):
        for r in self._reservas:
            if r.id == reserva_id:
                return r
        raise ReservaNoExiste("La reserva no existe.")

    def listar_reservas(self):
        return list(self._reservas)

    def obtener_reserva(self, reserva_id):
        return self._buscar(reserva_id)

    def modificar_reserva(self, reserva_id, nueva_sala_id, nueva_fecha, nueva_hora_inicio, nueva_hora_fin, ahora, salas_validas):
        reserva = self._buscar(reserva_id)

        if reserva.estado == EstadoReserva.CANCELADA:
            raise YaCancelada("No se puede modificar una reserva cancelada.")

        if nueva_hora_fin <= nueva_hora_inicio:
            raise ValueError("La hora de fin debe ser posterior a la de inicio.")
        
        validar_reserva(nueva_sala_id, nueva_fecha, nueva_hora_inicio, ahora, salas_validas)

        for r in self._reservas:
            if (r.id != reserva_id
                    and r.sala_id == nueva_sala_id
                    and r.fecha == nueva_fecha
                    and r.estado == EstadoReserva.CONFIRMADA
                    and nueva_hora_inicio < r.hora_fin
                    and nueva_hora_fin > r.hora_inicio):
                raise HuecoOcupado("La sala ya está reservada en ese horario.")

        reserva.sala_id = nueva_sala_id
        reserva.fecha = nueva_fecha
        reserva.hora_inicio = nueva_hora_inicio
        return reserva

    def calcular_precio(self, hora_inicio, hora_fin):
        duracion = hora_fin - hora_inicio
        if duracion <= 0:
            raise ValueError("La hora de fin debe ser posterior a la de inicio.")
        if duracion == 0.5:
            return PRECIOS["media_hora"]
        elif duracion == 1:
            return PRECIOS["hora"]
        elif duracion == 12:  # 08:00 a 20:00
            return PRECIOS["dia"]
        else:
            raise ValueError("Duración no soportada.")

    def completar_reserva(self, reserva_id):
        reserva = self._buscar(reserva_id)

        if reserva.estado == EstadoReserva.CANCELADA:
            raise YaCancelada("No se puede completar una reserva cancelada.")
        if reserva.estado == EstadoReserva.COMPLETADA:
            raise YaCancelada("La reserva ya está completada.")

        reserva.estado = EstadoReserva.COMPLETADA
        return reserva

    def filtrar_reservas(self, sala_id=None, fecha=None):
        resultado = []
        for r in self._reservas:
            if sala_id is not None and r.sala_id != sala_id:
                continue
            if fecha is not None and r.fecha != fecha:
                continue
            resultado.append(r)
        return resultado