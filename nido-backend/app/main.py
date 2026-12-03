from datetime import date, datetime
from fastapi import FastAPI, HTTPException, Response
from fastapi import Request
from fastapi.responses import JSONResponse
from app.service import ServicioReservas
from app.schemas import (
    ReservaIn,
    ReservaOut,
    ReservaUpdateIn,
    PrecioIn,
    PrecioOut
)
from app.errors import (
    ErrorReserva,
    ReservaNoExiste,
    HuecoOcupado,
    YaCancelada
)


app = FastAPI(title="NIDO API")
servicio = ServicioReservas()

SALAS = [1, 2, 3, 4, 5]  # Provisional: datos de los tests


@app.get("/")
def raiz():
    return {"mensaje": "Bienvenidos a NIDO API"}


@app.exception_handler(ErrorReserva)
async def error_reserva(request: Request, exc: ErrorReserva):
    codigo = 422

    if isinstance(exc, ReservaNoExiste):
        codigo = 404

    elif isinstance(exc, (HuecoOcupado, YaCancelada)):
        codigo = 409

    return JSONResponse(
        status_code=codigo,
        content={"detail": str(exc)}
    )

# POST - Crear una reserva
@app.post("/reservas", response_model=ReservaOut, status_code=201)
def crear_reserva(datos: ReservaIn):
    try:
        return servicio.crear_reserva(
            datos.sala_id,
            datos.fecha,
            datos.hora_inicio,
            datos.hora_fin,
            datetime.now(),
            SALAS
        )
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc))


# GET - Listar y filtrar reservas
@app.get("/reservas", response_model=list[ReservaOut])
def listar_reservas(
    sala_id: int | None = None,
    fecha: date | None = None
):
    return servicio.filtrar_reservas(sala_id, fecha)


# GET - Consultar una reserva por ID
@app.get("/reservas/{reserva_id}", response_model=ReservaOut)
def obtener_reserva(reserva_id: str):
    return servicio.obtener_reserva(reserva_id)

# PATCH - Modificar una reserva
@app.patch("/reservas/{reserva_id}", response_model=ReservaOut)
def modificar_reserva(reserva_id: str, datos: ReservaUpdateIn):
    actual = servicio.obtener_reserva(reserva_id)
    cambios = datos.model_dump(exclude_unset=True)

    if any(v is None for v in cambios.values()):
        raise HTTPException(422, detail="No se admite null")

    try:
        return servicio.modificar_reserva(
            reserva_id,
            cambios.get("sala_id", actual.sala_id),
            cambios.get("fecha", actual.fecha),
            cambios.get("hora_inicio", actual.hora_inicio),
            cambios.get("hora_fin", actual.hora_fin),
            datetime.now(),
            SALAS
        )
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc))


# DELETE - Cancelar una reserva
@app.delete("/reservas/{reserva_id}", status_code=204)
def cancelar_reserva(reserva_id: str):
    servicio.cancelar_reserva(reserva_id)
    return Response(status_code=204)


# POST - Calcular el precio de una reserva
@app.post("/precios", response_model=PrecioOut)
def calcular_precio(datos: PrecioIn):
    try:
        return {
            "precio": servicio.calcular_precio(
                datos.hora_inicio,
                datos.hora_fin
            )
        }
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc))