
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt

from app.errors import CredencialesInvalidas, TokenInvalido
from app.model import Usuario


# CONFIGURACIÓN JWT

SECRET_KEY = "cambia-esta-clave-en-produccion"
ALGORITHM = "HS256"
MINUTOS_EXPIRACION = 30


# TOKENS REVOCADOS
# Almacena el identificador del token y su fecha de expiración.
# Esta implementación es temporal y funciona en un único proceso.

TOKENS_REVOCADOS: dict[str, float] = {}


# CONTRASEÑAS

def generar_hash_password(password: str) -> str:
    """
    Genera un hash seguro de la contraseña utilizando PBKDF2.
    Cada usuario obtiene un salt aleatorio.
    """
    salt = secrets.token_hex(16)

    hash_password = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    ).hex()

    return f"{salt}${hash_password}"


def verificar_password(password: str, password_hash: str) -> bool:
    """
    Comprueba si una contraseña coincide con su hash almacenado.
    """
    try:
        salt, hash_guardado = password_hash.split("$", 1)
    except ValueError:
        return False

    hash_calculado = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    ).hex()

    return hmac.compare_digest(hash_calculado, hash_guardado)


# TOKENS JWT

def crear_token(usuario_id: str) -> str:
    """
    Genera un JWT único para el usuario.
    Incluye identificador, fecha de emisión y caducidad.
    """
    ahora = datetime.now(timezone.utc)

    payload = {
        "sub": usuario_id,
        "iat": ahora,
        "exp": ahora + timedelta(minutes=MINUTOS_EXPIRACION),
        "jti": secrets.token_urlsafe(16),
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM,
    )


def _decodificar_token(token: str) -> dict:
    """
    Verifica la firma, el algoritmo y la caducidad del JWT.
    """
    try:
        return jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )

    except jwt.ExpiredSignatureError:
        raise TokenInvalido("El token ha caducado.")

    except jwt.InvalidTokenError:
        raise TokenInvalido("El token no es válido.")


def verificar_token(token: str) -> str:
    """
    Comprueba que el JWT sea válido y no esté revocado.
    Devuelve el identificador del usuario.
    """
    payload = _decodificar_token(token)

    usuario_id = payload.get("sub")
    jti = payload.get("jti")

    if not usuario_id:
        raise TokenInvalido(
            "El token no contiene un usuario."
        )

    if not jti:
        raise TokenInvalido(
            "El token no contiene un identificador."
        )

    ahora = datetime.now(timezone.utc).timestamp()

    # Eliminar tokens revocados que ya han caducado.
    expirados = [
        identificador
        for identificador, expiracion in TOKENS_REVOCADOS.items()
        if expiracion <= ahora
    ]

    for identificador in expirados:
        del TOKENS_REVOCADOS[identificador]

    # Comprobar si el usuario ha cerrado sesión.
    if jti in TOKENS_REVOCADOS:
        raise TokenInvalido(
            "La sesión ha sido cerrada."
        )

    return usuario_id


def revocar_token(token: str) -> None:
    """
    Revoca un JWT hasta su fecha de expiración.
    """
    payload = _decodificar_token(token)

    jti = payload.get("jti")
    expiracion = payload.get("exp")

    if not jti or expiracion is None:
        raise TokenInvalido(
            "El token no es válido para cerrar sesión."
        )

    TOKENS_REVOCADOS[jti] = float(expiracion)


# USUARIOS EN MEMORIA

class AuthService:
    def __init__(self):
        self._usuarios: list[Usuario] = []

    def registrar_usuario(
        self,
        email: str,
        nombre: str,
        password: str,
    ) -> Usuario:
        """
        Registra un usuario y evita duplicados por email.
        """
        from app.errors import EmailYaRegistrado

        email = email.strip().lower()

        for usuario in self._usuarios:
            if usuario.email == email:
                raise EmailYaRegistrado(
                    "El email ya está registrado."
                )

        usuario = Usuario(
            id=str(len(self._usuarios) + 1),
            email=email,
            nombre=nombre.strip(),
            password_hash=generar_hash_password(password),
        )

        self._usuarios.append(usuario)

        return usuario

    def autenticar(
        self,
        email: str,
        password: str,
    ) -> Usuario:
        """
        Comprueba las credenciales del usuario.
        """
        email = email.strip().lower()

        for usuario in self._usuarios:
            if usuario.email == email:
                if verificar_password(
                    password,
                    usuario.password_hash,
                ):
                    return usuario

                raise CredencialesInvalidas(
                    "Email o contraseña incorrectos."
                )

        raise CredencialesInvalidas(
            "Email o contraseña incorrectos."
        )

    def obtener_usuario(self, token: str) -> Usuario:
        """
        Obtiene el usuario asociado a un JWT válido.
        """
        usuario_id = verificar_token(token)

        for usuario in self._usuarios:
            if usuario.id == usuario_id:
                return usuario

        raise TokenInvalido(
            "El usuario del token no existe."
        )
