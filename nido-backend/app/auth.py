import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt

from app.errors import CredencialesInvalidas, TokenInvalido
from app.model import Usuario

# En producción esto va en una variable de entorno, no en el código.
SECRET_KEY = "cambia-esta-clave-en-produccion"
ALGORITHM = "HS256"
MINUTOS_EXPIRACION = 30



# Contraseñas

def generar_hash_password(password: str) -> str:
    # Salt aleatorio por usuario: dos personas con la misma contraseña
    # tendrán hashes distintos.
    salt = secrets.token_hex(16)

    hash_password = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    ).hex()

    # Guardamos salt y hash juntos para poder verificar después.
    return f"{salt}${hash_password}"


def verificar_password(password: str, password_hash: str) -> bool:
    salt, hash_guardado = password_hash.split("$", 1)

    hash_calculado = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    ).hex()

    # compare_digest evita ataques de temporización.
    return hmac.compare_digest(hash_calculado, hash_guardado)


# Tokens JWT

def crear_token(usuario_id: str) -> str:
    ahora = datetime.now(timezone.utc)

    payload = {
        "sub": usuario_id,  # a quién pertenece el token
        "iat": ahora,        # cuándo se emitió
        "exp": ahora + timedelta(minutes=MINUTOS_EXPIRACION),  # caducidad
    }

    # Firma el payload con la clave secreta.
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def verificar_token(token: str) -> str:
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],  # indicar el algoritmo evita confusión de algoritmos
        )
    except jwt.ExpiredSignatureError:
        raise TokenInvalido("El token ha caducado.")
    except jwt.InvalidTokenError:
        raise TokenInvalido("El token no es válido.")

    usuario_id = payload.get("sub")

    if usuario_id is None:
        raise TokenInvalido("El token no contiene un usuario.")

    return usuario_id



# Usuarios en memoria

class AuthService:
    def __init__(self):
        self._usuarios: list[Usuario] = []

    def registrar_usuario(self, email: str, nombre: str, password: str) -> Usuario:
        from app.errors import EmailYaRegistrado

        email = email.strip().lower()

        for usuario in self._usuarios:
            if usuario.email == email:
                raise EmailYaRegistrado("El email ya está registrado.")

        usuario = Usuario(
            id=str(len(self._usuarios) + 1),
            email=email,
            nombre=nombre.strip(),
            password_hash=generar_hash_password(password),
        )

        self._usuarios.append(usuario)
        return usuario

    def autenticar(self, email: str, password: str) -> Usuario:
        email = email.strip().lower()

        for usuario in self._usuarios:
            if usuario.email == email:
                if verificar_password(password, usuario.password_hash):
                    return usuario

                raise CredencialesInvalidas("Email o contraseña incorrectos.")

        # Mismo error si el email no existe: no revelamos qué falló.
        raise CredencialesInvalidas("Email o contraseña incorrectos.")

    def obtener_usuario(self, token: str) -> Usuario:
        usuario_id = verificar_token(token)

        for usuario in self._usuarios:
            if usuario.id == usuario_id:
                return usuario

        raise TokenInvalido("El usuario del token no existe.")