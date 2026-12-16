### MySQL connection

Start the MySQL service with `docker compose up -d` in `nido-infrastructures`.
Install the backend dependencies and start FastAPI from `nido-backend`:

```powershell
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

`GET /health/database` checks the connection and returns 503 when MySQL is unavailable.
The connection uses `MYSQL_HOST` (default `127.0.0.1`), `MYSQL_PORT` (default
`3307`), `MYSQL_USER` (default `root`), `MYSQL_PASSWORD` (default `nido_123`),
and `MYSQL_DATABASE` (default `nido_db`). These defaults match the local Compose
configuration; override them for other environments. From a container on the
Compose network, use `MYSQL_HOST=mysql` and `MYSQL_PORT=3306`.

Reservations are stored in MySQL, including half-hour intervals and statuses.
See `nido-infrastructures/README.md` for fresh database setup.

For an integration test against a freshly initialized MySQL database, set
`$env:MYSQL_INTEGRATION_TEST='1'` and run `python -m pytest tests/test_mysql_integration.py`.
The test inserts and removes its own reservation.