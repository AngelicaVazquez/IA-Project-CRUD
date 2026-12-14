
# Clase base de todos los errores relacionados con reservas.
class ErrorReserva(Exception):
    pass


# Se lanza cuando la hora no está dentro del horario permitido.
class HoraInvalida(ErrorReserva):
    pass


# Se lanza cuando el identificador de sala no es válido.
class SalaInvalida(ErrorReserva):
    pass


# Se lanza cuando se intenta reservar en una fecha u hora pasada.
class FechaPasada(ErrorReserva):
    pass


# Se lanza cuando la sala tiene una reserva confirmada que se solapa.
class HuecoOcupado(ErrorReserva):
    pass


# Se lanza cuando el identificador de reserva no existe.
class ReservaNoExiste(ErrorReserva):
    pass


# Se lanza cuando se intenta operar sobre una reserva ya cancelada.
class YaCancelada(ErrorReserva):
    pass

class EmailYaRegistrado(ErrorReserva):
    pass


class CredencialesInvalidas(ErrorReserva):
    pass


class TokenInvalido(ErrorReserva):
    pass

class EmaiYaRegistrado(ErrorReserva):
    pass