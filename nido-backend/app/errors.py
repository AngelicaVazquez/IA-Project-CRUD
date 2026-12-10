# clase base de todos los errores relacionados con reservas.
class ErrorReserva(Exception):
    pass

# se lanza cuando la hora de inicio no está dentro del horario perminitido.
class HoraInvalida(ErrorReserva):
    pass

# se lanza cuandi el sala_id no pertenece a las salas válidas
class SalaInvalida(ErrorReserva):
    pass

# se lanza cuando se intenta reservar en una fecha u hora que ya ha pasado.
class FechaPasada(ErrorReserva):
    pass

# se lanza cuando la sala ya tiene una reserva confirmada que se solapa con
# el horario solicitado
class HuecoOcupado(ErrorReserva):
    pass

# se lanza cuando se busca, modifica, cancela, o completa una reserva con un
# ID que no existe.
class ReservaNoExiste(ErrorReserva):
    pass

# se lanza cuando se intenta cancelar, modificar, o completar una reserva que
# ya está cancelada.
class YaCancelada(ErrorReserva):
    pass

class EmailYaRegistrado(ErrorReserva):
    pass


class CredencialesInvalidas(ErrorReserva):
    pass


class TokenInvalido(ErrorReserva):
    pass