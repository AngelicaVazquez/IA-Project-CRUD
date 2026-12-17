import os
from pathlib import Path

import pymysql
from dotenv import load_dotenv
from fastapi import HTTPException


# ============================================================
# CONFIGURACIÓN DEL ENTORNO
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / "nido-infrastructures" / ".env"

load_dotenv(ENV_FILE)


# ============================================================
# CONFIGURACIÓN MYSQL
# ============================================================

def _database_config():
    password = os.getenv("MYSQL_PASSWORD")

    if not password:
        raise RuntimeError(
            "MYSQL_PASSWORD es obligatorio. "
            "Configura las variables de entorno."
        )

    return {
        "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
        "port": int(os.getenv("MYSQL_PORT", "3307")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": password,
        "database": os.getenv("MYSQL_DATABASE", "nido_db"),
    }


# ============================================================
# CONEXIÓN A BASE DE DATOS
# ============================================================

def get_db():
    try:
        connection = pymysql.connect(
            **_database_config(),
            connect_timeout=5,
        )

    except pymysql.MySQLError as exc:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        ) from exc

    try:
        yield connection

    finally:
        connection.close()