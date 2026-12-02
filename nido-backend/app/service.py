from datetime import date, datetime
from app.model import Reserva, EstadoReserva
from app.errors import HuecoOcupado, ReservaNoExiste, YaCancelada
from app.rules import validar_reserva

PRECIO_POR_HORA = 15.0

class ServicioReservas:
    def __init__(self):
        self._reservas = []

    def crear_reserva(self, sala_id, fecha, hora_inicio, hora_fin, ahora, salas_validas):
        
        validar_reserva(sala_id, fecha, hora_inicio, ahora, salas_validas)

        # con esto impedimos crear una reserva con duración cero o negativa.
        # ejemplo: 10:00 a 10:00
        if hora_fin <= hora_inicio:
            raise ValueError("La hora de fin debe ser posterior a la de inicio.")
        # recorremos todas las reservas existentes
        for r in self._reservas:
            # comprobamos si hay conflicto
            # debe ser misma sala y fecha
            # solo cuentan reservas CONFIRMADA
            # si hay solapamiento
            if (r.sala_id == sala_id
                    and r.fecha == fecha
                    and r.estado == EstadoReserva.CONFIRMADA
                    and hora_inicio < r.hora_fin
                    and hora_fin > r.hora_inicio):
                raise HuecoOcupado("La sala ya está reservada en ese horario.")

        # crea objeto Reserva.
        # ID se calcula como nº reservas + 1.
        # a reparar ya que hay probabilidades de duplicacion de IDs si se eliminan reseravs.
        nueva = Reserva(
            id=str(len(self._reservas) + 1),
            sala_id=sala_id,
            fecha=fecha,
            hora_inicio=hora_inicio,
            hora_fin=hora_fin,
        )
        # guardamos la reserva y devolvemos la reserva creada.
        self._reservas.append(nueva)
        return nueva

    # busca la reserva por su ID, si no existe, _buscar lanza ReservaNoExiste.
    # impide cancelar dos veces la misma reserva.
    # cambia el estado a CANCELADA.
    def cancelar_reserva(self, reserva_id):
        reserva = self._buscar(reserva_id)
        if reserva.estado == EstadoReserva.CANCELADA:
            raise YaCancelada("La reserva ya está cancelada.")
        reserva.estado = EstadoReserva.CANCELADA
        return reserva

    # recorre las reservas y devuelve la primera cuyo ID coincida.
    # si termina el bucle sin encontrarla, lanza ReservaNoExiste.
    def _buscar(self, reserva_id):
        for r in self._reservas:
            if r.id == reserva_id:
                return r
        raise ReservaNoExiste("La reserva no existe.")

    # devuelve una copia de la lista de reservas.
    # al usar list() evitamos que quien reciba la lista pueda modificar
    # directamente la lista interna del servicio.
    def listar_reservas(self):
        return list(self._reservas)

    # devuelve una reserva concreta por ID
    # si no existe, lanza ReservaNoExiste.
    def obtener_reserva(self, reserva_id):
        return self._buscar(reserva_id)

    # busca la reserva que se quiere modifiacar.
    def modificar_reserva(self, reserva_id, nueva_sala_id, nueva_fecha, nueva_hora_inicio, nueva_hora_fin, ahora, salas_validas):
        reserva = self._buscar(reserva_id)

        # impide modificar una reserva cancelada
        if reserva.estado == EstadoReserva.CANCELADA:
            raise YaCancelada("No se puede modificar una reserva cancelada.")

        # comprueba que el nuevo intervalo tenga una duración válida.
        if nueva_hora_fin <= nueva_hora_inicio:
            raise ValueError("La hora de fin debe ser posterior a la de inicio.")

        # valida la nueva sala, fecha y hora de inicio0
        validar_reserva(nueva_sala_id, nueva_fecha, nueva_hora_inicio, ahora, salas_validas)

        # recorremos las reservas, pero excluimos la reserva que se está modificando
        # comprobamos que la nueva reserva no se solape con otra confirmada
        # actualiza la sala, fecha y hora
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
        reserva.hora_fin = nueva_hora_fin
        return reserva

    def calcular_precio(self, hora_inicio, hora_fin):
        # calcula cuántas horas dura la reserva.
        duracion = hora_fin - hora_inicio
        # rechaza duraciones cero o negativas
        if duracion <= 0:
            raise ValueError("La hora de fin debe ser posterior a la de inicio.")
        return duracion * PRECIO_POR_HORA

    def completar_reserva(self, reserva_id):
        # busca la reserva por ID.
        reserva = self._buscar(reserva_id)
        # impide completar una reserva cancelada
        if reserva.estado == EstadoReserva.CANCELADA:
            raise YaCancelada("No se puede completar una reserva cancelada.")
        # impide completar dos veces la misma reserva
        if reserva.estado == EstadoReserva.COMPLETADA:
            raise YaCancelada("La reserva ya está completada.")
        # cambia el estado a COMPLETADA y devuelve la reserva.
        reserva.estado = EstadoReserva.COMPLETADA
        return reserva

    # permite filtrar por sala, por fecha, por ambos o por nada.
    # None = ese filtro no se aplica
    # si se ha podido filtrar por sala y la reserva no coincide, la descarta.
    # añade las reservas que cumplen todos los filtros y devuelve el resultado.
    def filtrar_reservas(self, sala_id=None, fecha=None):
        resultado = []
        for r in self._reservas:
            if sala_id is not None and r.sala_id != sala_id:
                continue
            if fecha is not None and r.fecha != fecha:
                continue
            resultado.append(r)
        return resultado