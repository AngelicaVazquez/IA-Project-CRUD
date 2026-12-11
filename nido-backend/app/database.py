import os

import pymysql
from fastapi import HTTPException


def get_db():
    try:
        connection = pymysql.connect(
            host=os.getenv("MYSQL_HOST", "127.0.0.1"),
            port=int(os.getenv("MYSQL_PORT", "3307")),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", "nido_123"),
            database=os.getenv("MYSQL_DATABASE", "nido_db"),
            connect_timeout=5,
        )
    except pymysql.MySQLError as exc:
        raise HTTPException(status_code=503, detail="Database unavailable") from exc

    try:
        yield connection
    finally:
        connection.close()