# Documentación del proyecto

## Nido Coworking

Reserva de salas de coworking por horas

**Angular · API REST · MySQL**

10 de diciembre de 2026

---

## Introducción

Nido Coworking es una aplicación web para reservar salas de coworking por horas. Una persona elige un día y un horario, ve qué salas están libres, reserva una y después puede consultar, editar o cancelar sus reservas.

El proyecto nace del enunciado del bootcamp IA-Project-CRUD: un cliente (aquí, un coworking) necesita sustituir un proceso manual por una API REST y una base de datos SQL, con una interfaz para usarlas.

Repositorio: `AngelicaVazquez/IA-Project-CRUD`. Esta documentación se completa a medida que se conectan las piezas. La parte de la API está descrita a partir de su Swagger.

## 1. Visión general

El sistema tiene tres partes que se comunican en cadena:

```text
Frontend (Angular)  --peticiones HTTP-->  Backend (API REST)  --consultas SQL-->  Base de datos (MySQL)
Frontend (Angular)  <--respuestas JSON--  Backend (API REST)  <--resultados-----  Base de datos (MySQL)
```

| Parte | Carpeta | Qué hace |
|---|---|---|
| Frontend | `nido-Frontend/` | La interfaz web en Angular: pantallas, formularios y avisos. |
| Backend | `nido-backend/` | Las reglas de las reservas (qué se puede reservar y qué no) y la API REST que las expone. |
| Base de datos | `nido-infrastructures/` | MySQL 8 en Docker, con las tablas y los datos iniciales. |

Además, `docs/databases/nido_uml.png` contiene el diagrama de la base de datos.

## 2. Estructura del repositorio

```text
IA-Project-CRUD/
├── docs/
│   └── databases/nido_uml.png          Diagrama de la base de datos
├── nido-Frontend/                  Aplicación Angular
│   ├── src/app/
│   │   ├── core/                   Modelos, datos de ejemplo y servicios
│   │   ├── layout/                  Marco de la app: app-shell, sidebar, topbar
│   │   ├── pages/                   Pantallas de la aplicación
│   │   └── shared/ui/                Componentes reutilizables: booking-list, page-header
│   └── public/                    Favicon e iconos del menú
├── nido-backend/                   Reglas de negocio y API en Python
│   ├── app/                       model, schemas, rules, availability, service, errors
│   └── tests/                     Tests con pytest
├── nido-infrastructures/            Entorno de desarrollo
│   └── docker-compose.yml           MySQL 8
└── db/init.sql                   Tablas y datos iniciales
```

## 3. Base de datos

Motor: MySQL 8.0. Base de datos: `nido_db`. Se crea con `nido-infrastructures/db/init.sql`.

### Tablas

#### `time_slots`: franjas horarias (una por hora)

| Columna | Tipo | Notas |
|---|---|---|
| `id_time_slot` | TINYINT UNSIGNED, PK, autoincremental | |
| `start_time` | TIME | |
| `end_time` | TIME | Debe ser mayor que `start_time` |

Se cargan 24 franjas, de 00:00-01:00 a 23:00-24:00. Como el id es autoincremental, la franja de las 08:00 tiene el id 9.

#### `rooms`: salas

| Columna | Tipo | Notas |
|---|---|---|
| `id_room` | SMALLINT UNSIGNED, PK, autoincremental | |
| `name` | VARCHAR(100) | Único |

Se cargan 5 salas: Roble, Pino, Olivo, Sauce y Cedro.

#### `reservations`: reservas

| Columna | Tipo | Notas |
|---|---|---|
| `id_reservation` | INT UNSIGNED, PK, autoincremental | |
| `id_room` | SMALLINT UNSIGNED, FK a rooms | Si se borra la sala, se borran sus reservas |
| `date` | DATE | |
| `id_start_slot` | TINYINT UNSIGNED, FK a time_slots | Primera hora reservada |
| `id_end_slot` | TINYINT UNSIGNED, FK a time_slots | Última hora reservada |

El fin no puede ser anterior al inicio (`id_end_slot >= id_start_slot`). Si son la misma franja, la reserva dura 1 hora.

#### `users`: usuarios

| Columna | Tipo | Notas |
|---|---|---|
| `id_user` | INT UNSIGNED, PK, autoincremental | |
| `name` | VARCHAR(100) | |
| `email` | VARCHAR(255) | Único |
| `password_hash` | VARCHAR(255) | Contraseña cifrada, nunca en texto plano |
| `created_at` | TIMESTAMP | Fecha de alta, por defecto la actual |

### Relaciones

- Una sala tiene muchas reservas (1 a N).
- Una franja puede ser el inicio de muchas reservas y el fin de muchas reservas (dos relaciones 1 a N).

### Cómo se sabe si una sala está libre

No existe una tabla de disponibilidad: se calcula consultando las reservas. Dos reservas de la misma sala y el mismo día se solapan cuando:

```text
inicio_A <= fin_B   Y   inicio_B <= fin_A
```

Si una sala no tiene ninguna reserva que se solape con el horario pedido, está libre.

## 4. API REST

La API expone las reservas y la disponibilidad de salas. Está documentada con Swagger (página interactiva `/docs` del servidor), donde se pueden probar todas las operaciones.

### Resumen de endpoints

| Método | Ruta | Para qué sirve |
|---|---|---|
| GET | `/` | Ruta raíz de la API |
| POST | `/reservas` | Crear una reserva |
| GET | `/reservas` | Listar reservas (con filtros opcionales) |
| GET | `/reservas/{reserva_id}` | Obtener una reserva |
| PATCH | `/reservas/{reserva_id}` | Modificar una reserva |
| DELETE | `/reservas/{reserva_id}` | Cancelar una reserva |
| POST | `/precios` | Calcular el precio de un horario |
| GET | `/salas-libres` | Consultar qué salas están libres a una fecha y hora |
| GET | `/salas/{sala_id}/reservas` | Reservas de una sala en un día |

### Datos de una reserva

Con estos campos se envía una reserva (al crearla o modificarla):

| Campo | Tipo | Significado |
|---|---|---|
| `sala_id` | entero | Sala elegida |
| `fecha` | fecha (AAAA-MM-DD) | Día de la reserva |
| `hora_inicio` | entero | Hora de comienzo (por ejemplo, 8 para las 08:00) |
| `hora_fin` | entero | Hora de finalización |

Y al recibirla, la API añade dos campos más:

| Campo | Tipo | Significado |
|---|---|---|
| `id` | texto | Identificador de la reserva |
| `estado` | texto | Situación de la reserva: confirmed, cancelled o completed |

Ejemplo de respuesta:

```json
{
  "id": "1",
  "sala_id": 1,
  "fecha": "2026-12-10",
  "hora_inicio": 8,
  "hora_fin": 9,
  "estado": "confirmed"
}
```

### Detalle de cada endpoint

#### POST `/reservas`: crear una reserva

- Cuerpo: `sala_id`, `fecha`, `hora_inicio`, `hora_fin`.
- Respuesta correcta: 201 con la reserva creada (incluye `id` y `estado`).
- Error de datos: 422 con el detalle de qué campo es incorrecto.

#### GET `/reservas`: listar reservas

- Parámetros opcionales (en la URL): `sala_id` y `fecha`. Se pueden usar solos, juntos o ninguno. Por ejemplo, `/reservas/sala_id=2&fecha=2026-12-10`.
- Respuesta correcta: 200 con la lista de reservas que cumplen los filtros.

#### GET `/reservas/{reserva_id}`: obtener una reserva

- Parámetro de ruta: `reserva_id`, el identificador de la reserva.
- Respuesta correcta: 200 con la reserva.

#### PATCH `/reservas/{reserva_id}`: modificar una reserva

- Parámetro de ruta: `reserva_id`.
- Cuerpo: `sala_id`, `fecha`, `hora_inicio`, `hora_fin` (los nuevos valores).
- Respuesta correcta: 200 con la reserva ya actualizada.

#### DELETE `/reservas/{reserva_id}`: cancelar una reserva

- Parámetro de ruta: `reserva_id`.
- Respuesta correcta: 204 (sin contenido).

#### POST `/precios`: calcular el precio

- Cuerpo: `hora_inicio` y `hora_fin`.
- Respuesta correcta: 200 con el importe.

```json
{ "precio": 30 }
```

El precio es el número de horas por el precio de la hora (15 €/hora, definido en `service.py`).

#### GET `/salas-libres`: salas libres

- Parámetros obligatorios (en la URL): `fecha` y `hora`. Por ejemplo, `/salas-libres?fecha=2026-12-10&hora=10`.
- Respuesta correcta: 200 con la lista de identificadores de las salas libres.

```json
[1, 2, 4, 5]
```

#### GET `/salas/{sala_id}/reservas`: reservas de una sala

- Parámetro de ruta: `sala_id`.
- Parámetro obligatorio (en la URL): `fecha`.
- Respuesta correcta: 200 con las reservas de esa sala en ese día.

### Errores de validación

Cuando los datos enviados no son válidos (por ejemplo, un texto donde debería ir un número o una fecha mal escrita), la API responde 422 con este formato:

```json
{
  "detail": [
    { "loc": ["body", "fecha"], "msg": "mensaje explicativo", "type": "tipo_de_error" }
  ]
}
```

`loc` indica dónde está el problema (en el cuerpo, en la URL...) y `msg` explica qué ocurre.

## 5. Reglas de negocio (backend)

La carpeta `nido-backend/app/` contiene las reglas de las reservas, separadas de la API para poder probarlas por sí solas.

| Archivo | Qué contiene |
|---|---|
| `model.py` | Reserva (id, sala, fecha, hora de inicio, hora de fin, estado) y `EstadoReserva`. |
| `schemas.py` | Los formatos de datos que entran y salen de la API (validados con Pydantic). |
| `rules.py` | `validar_reserva`: comprueba que la hora, la sala y la fecha son válidas. |
| `availability.py` | Consultas de disponibilidad: `salas_libres`, `reservas_de_sala` y `disponibilidad_salas`. |
| `service.py` | `ServicioReservas`: crear, listar, obtener, modificar, cancelar, completar, filtrar y calcular el precio. |
| `errors.py` | Los errores propios del negocio. |

### Qué se comprueba al reservar

1. Horario: la hora de inicio debe estar entre las 8 y las 19 (el coworking abre de 08:00 a 20:00).
2. Sala: debe ser una sala existente.
3. Fecha: no se puede reservar en el pasado (ni una hora que ya ha pasado hoy).
4. Duración: la hora de fin debe ser posterior a la de inicio.
5. Ocupación: la sala no puede tener ya otra reserva confirmada que se solape con ese horario.

### Estados de una reserva

| Estado | Significado |
|---|---|
| `confirmed` | Reserva activa |
| `cancelled` | Reserva cancelada: no ocupa la sala y ya no se puede modificar ni completar |
| `completed` | Reserva ya realizada |

Al modificar una reserva se aplican las mismas comprobaciones, pero la propia reserva no cuenta como ocupación (si no, no se podría cambiar nada manteniendo la misma sala).

### Errores del negocio

| Error | Cuándo se produce |
|---|---|
| `HoraInvalida` | La hora de inicio está fuera del horario permitido |
| `SalaInvalida` | La sala no existe |
| `FechaPasada` | Se intenta reservar en una fecha u hora que ya pasó |
| `HuecoOcupado` | La sala ya tiene una reserva confirmada que se solapa |
| `ReservaNoExiste` | No hay ninguna reserva con ese id |
| `YaCancelada` | La reserva ya estaba cancelada (o completada) y no admite más cambios |

## 6. Frontend

### Tecnologías

Angular ^22.3, con componentes standalone, señales (`signal`, `computed`) y el control de flujo `@if` / `@for`. Los avisos usan SweetAlert2, los tests Vitest y la tipografía es Plus Jakarta Sans. Los archivos de componente no llevan el sufijo `.component` (`topbar.ts`, `topbar.html`, `topbar.css`).

### Pantallas y rutas

Las pantallas principales cuelgan de `AppShell`, que dibuja el sidebar, la barra superior y, en el centro, la página activa. Login y registro son pantallas independientes, sin sidebar ni barra superior.

| Ruta | Pantalla | Qué hace |
|---|---|---|
| `/login` | Iniciar sesión | Formulario de email y contraseña; "Entrar" lleva a la página principal |
| `/registro` | Crear cuenta | Formulario de nombre, email y contraseña; al crearla avisa y lleva al login |
| `/` | | Redirige a `/nueva-reserva` |
| `/nueva-reserva` | Nueva reserva | Elegir fecha y horario, ver las salas libres, elegir una y confirmar |
| `/editar-reserva/:id` | Editar reserva | La misma pantalla, cargada con los datos de la reserva |
| `/mis-reservas` | Mis reservas | Listado de reservas; cada tarjeta tiene el botón Editar |
| `/cancelar-reserva` | Cancelar reserva | El mismo listado, con el botón Cancelar |

Las pantallas se descargan solo cuando se visitan (lazy loading).

### Componentes

| Componente | Función |
|---|---|
| `layout/app-shell` | Marco con sidebar a la izquierda, barra superior arriba y contenido |
| `layout/sidebar` | Menú de tres botones: Mis reservas, Nueva reserva, Cancelar reserva |
| `layout/topbar` | Migas de pan ("Workspace / título de la página") y fecha de hoy |
| `shared/ui/page-header` | Cabecera de cada página (etiqueta, título, subtítulo) |
| `shared/ui/booking-list` | Listado de reservas. Con `editable` muestra "Editar"; con `cancelable` muestra "Cancelar" |
| `pages/nueva-reserva/schedule-form` | Paso 1: fecha y horas de inicio y fin |
| `pages/nueva-reserva/room-picker` | Paso 2: salas libres para ese horario |
| `pages/nueva-reserva/booking-summary` | Paso 3: resumen y botón de confirmar |

### Cómo se reserva (flujo de "Nueva reserva")

1. En `schedule-form` el usuario elige la fecha y las horas "Desde" y "Hasta". El desplegable "Hasta" solo ofrece horas posteriores o iguales a la de inicio.
2. `room-picker` muestra las salas libres para ese día y horario, y se actualiza solo cuando cambia algo.
3. Al elegir una sala, `booking-summary` muestra el resumen y activa el botón de confirmar.
4. Al confirmar, sale una ventana de confirmación; después, un aviso abajo a la derecha ("Reserva creada").

Los tres componentes comparten un mismo store (`ReservaBorradorStore`) con la reserva que se está rellenando, así que no necesitan pasarse datos entre ellos.

### Editar y cancelar

- Editar: desde "Mis reservas", el botón "Editar" abre `/editar-reserva/:id`, que carga la reserva en el formulario. Se puede cambiar fecha, horas o sala. Al guardar, avisa ("Reserva actualizada") y vuelve a "Mis reservas". Al comprobar qué salas están libres, la propia reserva no cuenta como ocupada.
- Cancelar: desde "Cancelar reserva", el botón "Cancelar" pide confirmación y, al aceptar, avisa ("Reserva cancelada").

### Datos y servicios (`core/`)

| Archivo | Función |
|---|---|
| `models/` | Los tipos de datos: `Sala`, `FranjaHoraria`, `Reserva` |
| `mock/datos-mock.ts` | Datos de ejemplo: Sala 1 a 5, 12 franjas (08:00 a 20:00) y 3 reservas |
| `services/salas.service.ts` | Catálogo de salas |
| `services/franjas.service.ts` | Catálogo de franjas; traduce un id de franja a su hora |
| `services/reservas.service.ts` | Crear, actualizar, cancelar, buscar y comprobar si una sala está libre (`salaLibre`) |
| `services/reserva-borrador.store.ts` | Estado compartido de la reserva en curso; calcula las salas disponibles |

La interfaz accede siempre a los datos a través de estos servicios. Hoy trabajan con los datos de ejemplo en memoria; `app.config.ts` ya incluye `provideHttpClient(withFetch())` para hacer llamadas HTTP, de modo que los servicios pueden pasar a usar la API sin que cambien las pantallas.

### Avisos al usuario

Con SweetAlert2: una ventana centrada para confirmar (crear, guardar cambios, cancelar), un aviso pequeño abajo a la derecha que se cierra solo al terminar la acción, y una ventana de error si algo no se puede guardar.

## 7. Cómo se representa una reserva en cada parte

Cada capa describe la misma reserva a su manera. Esto es lo que hay que tener presente al comunicarlas:

| Dato | Frontend | API / backend | Base de datos |
|---|---|---|---|
| Identificador | `id` (número) | `id` (texto) | `id_reservation` (número) |
| Sala | `salaId` | `sala_id` | `id_room` |
| Día | `fecha` (AAAA-MM-DD) | `fecha` | `date` |
| Primera hora | `franjaInicioId` (id de franja) | `hora_inicio` (hora, entero) | `id_start_slot` (id de franja) |
| Última hora | `franjaFinId` (id de franja) | `hora_fin` (hora, entero) | `id_end_slot` (id de franja) |
| Estado | no tiene (cancelar la elimina) | `estado` | no tiene columna |
| Nombre de las salas | Sala 1 a Sala 5 (ejemplo) | solo ids | Roble, Pino, Olivo, Sauce, Cedro |

Las franjas del frontend son 12 (08:00 a 20:00, ids 1 a 12), mientras que la base de datos tiene 24 (las 08:00 son el id 9). La API trabaja directamente con la hora.

## 8. Poner el proyecto en marcha

### Base de datos

```bash
cd nido-infrastructures
docker compose up -d
```

- Servidor `localhost`, puerto `3307` (el contenedor usa el `3306` internamente), base de datos `nido_db`, usuario `root`. La contraseña está en `docker-compose.yml`.
- El script `init.sql` solo se ejecuta la primera vez, al crearse el volumen. Para empezar de cero: `docker compose down -v` y volver a levantarla.
- Para pararla: `docker compose down`.

### Backend (tests)

```bash
cd nido-backend
python -m venv .venv
source .venv/bin/activate          # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
```

Los tests cubren las reglas (`test_rules.py`), la disponibilidad (`test_availability.py`) y el servicio de reservas (`test_reservas.py`): crear, cancelar, listar, modificar, completar, filtrar, precio y solapamientos.

### Frontend

```bash
cd nido-Frontend
npm install
npm start                      # o: ng serve   (http://localhost:4200)
npm run build                   # compilación de producción
npm test                       # tests (Vitest)
```

> Última actualización: 10 de diciembre de 2026. Fuentes: rama `feature/Front` y `develop` del repositorio, y el Swagger de la API.