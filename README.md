# Nido Coworking

Aplicación web para **reservar salas de coworking por horas**. Eliges un día y un horario, ves qué salas
están libres, reservas una y después puedes consultar, editar o cancelar tus reservas.

Proyecto del bootcamp [IA-Project-CRUD](https://github.com/Bootcamp-P8-IA-Madrid/IA-Project-CRUD):
API REST + base de datos SQL + interfaz web.

## Qué incluye

| Parte | Carpeta | Tecnología |
|---|---|---|
| Frontend | [`nido-Frontend/`](nido-Frontend) | Angular 22, SweetAlert2 |
| Backend (reglas y API) | [`nido-backend/`](nido-backend) | Python, Pydantic, pytest |
| Base de datos | [`nido-infrastructures/`](nido-infrastructures) | MySQL 8.0 en Docker |

Diagrama de la base de datos: [`docs/databases/nido_uml.png`](docs/databases/nido_uml.png).

## Cómo funciona

```text
┌────────────────┐    peticiones HTTP    ┌────────────────┐    consultas SQL    ┌────────────────┐
│   Frontend     │ ───────────────────▶  │    Backend     │ ─────────────────▶  │  Base de datos │
│   (Angular)    │ ◀───────────────────  │  (API REST)    │ ◀─────────────────  │    (MySQL)     │
└────────────────┘     respuestas JSON   └────────────────┘      resultados     └────────────────┘
   lo que ve y usa                        reglas del negocio                      salas, franjas
   el usuario                             y validaciones                          y reservas
```

- **Base de datos:** tres tablas principales (`rooms`, `time_slots`, `reservations`) más `users`.
  Una sala está libre si no tiene ninguna reserva que se solape con el horario pedido.
- **Backend:** valida cada reserva (horario de 08:00 a 20:00, sala existente, fecha no pasada, sala no ocupada)
  y expone la API.
- **Frontend:** pantallas de *Nueva reserva*, *Mis reservas*, *Editar*, *Cancelar*, *Login* y *Registro*.

## API

Documentada con Swagger en la ruta `/docs` del servidor.

| Método | Ruta | Para qué sirve |
|---|---|---|
| `POST` | `/reservas` | Crear una reserva |
| `GET` | `/reservas` | Listar reservas (filtros opcionales `sala_id` y `fecha`) |
| `GET` | `/reservas/{reserva_id}` | Obtener una reserva |
| `PATCH` | `/reservas/{reserva_id}` | Modificar una reserva |
| `DELETE` | `/reservas/{reserva_id}` | Cancelar una reserva |
| `POST` | `/precios` | Calcular el precio de un horario |
| `GET` | `/salas-libres` | Salas libres a una `fecha` y `hora` |
| `GET` | `/salas/{sala_id}/reservas` | Reservas de una sala en una `fecha` |

Una reserva se envía con `sala_id`, `fecha` (`AAAA-MM-DD`), `hora_inicio` y `hora_fin`.

## Puesta en marcha

**Base de datos**

```bash
cd nido-infrastructures
docker compose up -d        # MySQL en localhost:3307, base de datos nido_db
```

**Backend (tests)**

```bash
cd nido-backend
python -m venv .venv
source .venv/bin/activate   # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
```

**Frontend**

```bash
cd nido-Frontend
npm install
npm start                   # http://localhost:4200
```

## Estructura

```text
├── docs/databases/         Diagrama de la base de datos
├── nido-Frontend/          Aplicación Angular
├── nido-backend/           Reglas de negocio, API y tests
└── nido-infrastructures/   Docker y script SQL de la base de datos
```

## Documentación completa

La explicación detallada del proyecto (base de datos, API endpoint a endpoint, reglas de negocio,
pantallas y componentes) está en [`docs/Documentacion-Nido-Coworking.odt`](docs/Documentacion-Nido-Coworking.odt).
