import os

import pymysql
from fastapi import HTTPException


def _database_config():
    production = os.getenv("APP_ENV", "development").lower() == "production"

    password = os.getenv("MYSQL_PASSWORD")
    if not password and not production:
        password = "nido_123"

    if not password:
        raise RuntimeError("MYSQL_PASSWORD es obligatorio.")

    return {
        "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
        "port": int(os.getenv("MYSQL_PORT", "3307")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": password,
        "database": os.getenv("MYSQL_DATABASE", "nido_db"),
    }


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
