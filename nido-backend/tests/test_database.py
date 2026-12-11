from unittest.mock import MagicMock

import pymysql
from fastapi.testclient import TestClient

from app import database
from app.main import app


def test_database_health_uses_configured_connection_and_closes(monkeypatch):
    connection = MagicMock()
    connect = MagicMock(return_value=connection)
    monkeypatch.setattr(database.pymysql, "connect", connect)
    monkeypatch.setenv("MYSQL_HOST", "mysql")
    monkeypatch.setenv("MYSQL_PORT", "3306")
    monkeypatch.setenv("MYSQL_USER", "nido")
    monkeypatch.setenv("MYSQL_PASSWORD", "secret")
    monkeypatch.setenv("MYSQL_DATABASE", "nido_db")

    with TestClient(app) as client:
        response = client.get("/health/database")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    connect.assert_called_once_with(
        host="mysql", port=3306, user="nido", password="secret",
        database="nido_db", connect_timeout=5,
    )
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.execute.assert_called_once_with("SELECT 1")
    connection.close.assert_called_once()


def test_database_health_reports_connection_failure(monkeypatch):
    monkeypatch.setattr(
        database.pymysql, "connect", MagicMock(side_effect=pymysql.MySQLError("secret"))
    )

    with TestClient(app) as client:
        response = client.get("/health/database")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}


def test_database_health_closes_connection_after_query_failure(monkeypatch):
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.execute.side_effect = pymysql.MySQLError("query failed")
    monkeypatch.setattr(database.pymysql, "connect", MagicMock(return_value=connection))

    with TestClient(app) as client:
        response = client.get("/health/database")

    assert response.status_code == 503
    connection.close.assert_called_once()