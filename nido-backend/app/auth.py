import os
import hashlib
import hmac
import secrets

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

import jwt
import pymysql

from fastapi import HTTPException

from app.database import get_db
from app.errors import (
    CredencialesInvalidas,
    EmailYaRegistrado,
    TokenInvalido,
)
from app.model import Usuario


# ============================================================
# CONFIGURACIÓN JWT
# ============================================================

APP_ENV = os.getenv("APP_ENV", "development").lower()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")

if not SECRET_KEY:
    if APP_ENV == "production":
        raise RuntimeError(
            "JWT_SECRET_KEY es obligatoria en producción."
        )
    SECRET_KEY = "nido-desarrollo-clave-segura-2026-32bytes"

ALGORITHM = "HS256"
MINUTOS_EXPIRACION = 30

if len(SECRET_KEY.encode("utf-8")) < 32:
    raise RuntimeError(
        "JWT_SECRET_KEY debe contener al menos 32 bytes."
    )

# ============================================================
# CONEXIONES MYSQL
# ============================================================

@contextmanager
def _conexion(conexion_existente=None):
    """
    Utiliza una conexión proporcionada por FastAPI
    o abre una conexión propia.
    """

    if conexion_existente is not None:
        yield conexion_existente
        return

    generador = get_db()

    try:
        conexion = next(generador)
        yield conexion
    finally:
        generador.close()


# ============================================================
# CONTRASEÑAS
# ============================================================

def generar_hash_password(password: str) -> str:
    """
    Genera un hash seguro mediante PBKDF2-HMAC-SHA256.
    """

    salt = secrets.token_hex(16)

    hash_password = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    ).hex()

    return f"{salt}${hash_password}"


def verificar_password(
    password: str,
    password_hash: str,
) -> bool:
    """
    Comprueba si una contraseña coincide con su hash.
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

    return hmac.compare_digest(
        hash_calculado,
        hash_guardado,
    )


# ============================================================
# JWT
# ============================================================

def crear_token(usuario_id: str) -> str:
    """
    Genera un JWT único para el usuario.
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
    Verifica firma, algoritmo y caducidad.
    """

    try:
        return jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )

    except jwt.ExpiredSignatureError:
        raise TokenInvalido(
            "El token ha caducado."
        )

    except jwt.InvalidTokenError:
        raise TokenInvalido(
            "El token no es válido."
        )


# ============================================================
# REVOCACIÓN PERSISTENTE DE TOKENS
# ============================================================

def verificar_token(
    token: str,
    db=None,
) -> str:
    """
    Comprueba que el JWT sea válido y no esté revocado.

    La revocación se consulta directamente en MySQL.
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

    try:
        with _conexion(db) as conexion:

            with conexion.cursor() as cursor:

                cursor.execute(
                    """
                    SELECT jti
                    FROM revoked_tokens
                    WHERE jti = %s
                    LIMIT 1
                    """,
                    (jti,),
                )

                revocado = cursor.fetchone()

    except pymysql.MySQLError as exc:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        ) from exc

    if revocado:
        raise TokenInvalido(
            "La sesión ha sido cerrada."
        )

    return usuario_id


def revocar_token(
    token: str,
    db=None,
) -> None:
    """
    Guarda la revocación del JWT en MySQL.

    La revocación permanece después de reiniciar FastAPI.
    """

    payload = _decodificar_token(token)

    jti = payload.get("jti")
    expiracion = payload.get("exp")

    if not jti or expiracion is None:
        raise TokenInvalido(
            "El token no es válido para cerrar sesión."
        )

    fecha_expiracion = datetime.fromtimestamp(
        float(expiracion),
        tz=timezone.utc,
    ).replace(tzinfo=None)

    try:
        with _conexion(db) as conexion:

            with conexion.cursor() as cursor:

                # Limpiar tokens que ya han caducado.
                cursor.execute(
                    """
                    DELETE FROM revoked_tokens
                    WHERE expires_at <= UTC_TIMESTAMP()
                    """
                )

                # Registrar la revocación.
                cursor.execute(
                    """
                    INSERT INTO revoked_tokens (
                        jti,
                        expires_at
                    )
                    VALUES (%s, %s)
                    ON DUPLICATE KEY UPDATE
                        expires_at = VALUES(expires_at)
                    """,
                    (
                        jti,
                        fecha_expiracion,
                    ),
                )

            conexion.commit()

    except pymysql.MySQLError as exc:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        ) from exc


# ============================================================
# SERVICIO DE AUTENTICACIÓN
# ============================================================

class AuthService:

    def __init__(self, db=None):
        """
        Acepta una conexión proporcionada por FastAPI.
        Si no recibe ninguna, obtiene una conexión propia.
        """

        self.db = db

    # --------------------------------------------------------
    # REGISTRO
    # --------------------------------------------------------

    def registrar_usuario(
        self,
        email: str,
        nombre: str,
        password: str,
    ) -> Usuario:

        email = email.strip().lower()
        nombre = nombre.strip()

        password_hash = generar_hash_password(password)

        try:
            with _conexion(self.db) as conexion:

                with conexion.cursor() as cursor:

                    cursor.execute(
                        """
                        INSERT INTO users (
                            name,
                            email,
                            password_hash
                        )
                        VALUES (%s, %s, %s)
                        """,
                        (
                            nombre,
                            email,
                            password_hash,
                        ),
                    )

                    usuario_id = str(cursor.lastrowid)

                conexion.commit()

        except pymysql.err.IntegrityError as exc:

            if exc.args and exc.args[0] == 1062:
                raise EmailYaRegistrado(
                    "El email ya está registrado."
                ) from exc

            raise HTTPException(
                status_code=503,
                detail="Database unavailable",
            ) from exc

        except pymysql.MySQLError as exc:

            raise HTTPException(
                status_code=503,
                detail="Database unavailable",
            ) from exc

        return Usuario(
            id=usuario_id,
            email=email,
            nombre=nombre,
            password_hash=password_hash,
        )

    # --------------------------------------------------------
    # LOGIN
    # --------------------------------------------------------

    def autenticar(
        self,
        email: str,
        password: str,
    ) -> Usuario:

        email = email.strip().lower()

        try:
            with _conexion(self.db) as conexion:

                with conexion.cursor() as cursor:

                    cursor.execute(
                        """
                        SELECT
                            id_user,
                            email,
                            name,
                            password_hash
                        FROM users
                        WHERE email = %s
                        """,
                        (email,),
                    )

                    fila = cursor.fetchone()

        except pymysql.MySQLError as exc:

            raise HTTPException(
                status_code=503,
                detail="Database unavailable",
            ) from exc

        if not fila:
            raise CredencialesInvalidas(
                "Email o contraseña incorrectos."
            )

        usuario = Usuario(
            id=str(fila[0]),
            email=fila[1],
            nombre=fila[2],
            password_hash=fila[3],
        )

        if not verificar_password(
            password,
            usuario.password_hash,
        ):
            raise CredencialesInvalidas(
                "Email o contraseña incorrectos."
            )

        return usuario

    # --------------------------------------------------------
    # RECUPERAR USUARIO MEDIANTE JWT
    # --------------------------------------------------------

    def obtener_usuario(
        self,
        token: str,
    ) -> Usuario:

        usuario_id = verificar_token(
            token,
            self.db,
        )

        try:
            with _conexion(self.db) as conexion:

                with conexion.cursor() as cursor:

                    cursor.execute(
                        """
                        SELECT
                            id_user,
                            email,
                            name,
                            password_hash
                        FROM users
                        WHERE id_user = %s
                        """,
                        (usuario_id,),
                    )

                    fila = cursor.fetchone()

        except pymysql.MySQLError as exc:

            raise HTTPException(
                status_code=503,
                detail="Database unavailable",
            ) from exc

        if not fila:
            raise TokenInvalido(
                "El usuario del token no existe."
            )

        return Usuario(
            id=str(fila[0]),
            email=fila[1],
            nombre=fila[2],
            password_hash=fila[3],
        )
