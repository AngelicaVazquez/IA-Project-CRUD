from datetime import date, datetime, timedelta

import pymysql
from fastapi import (
    Depends,
    FastAPI,
    HTTPException,
    Request,
    Response,
    status,
)
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from app.auth import AuthService, crear_token, revocar_token
from app.availability import disponibilidad_salas, reservas_de_sala
from app.database import get_db
from app.errors import (
    CredencialesInvalidas,
    EmailYaRegistrado,
    ErrorReserva,
    HuecoOcupado,
    ReservaNoExiste,
    TokenInvalido,
    YaCancelada,
)
from app.model import Usuario
from app.persistence import ServicioReservasMySQL
from app.rules import validar_hora_reserva
from app.schemas import (
    PrecioIn,
    PrecioOut,
    RegistroIn,
    ReservaIn,
    ReservaOut,
    ReservaUpdateIn,
    TokenOut,
    UsuarioOut,
)


app = FastAPI(title="NIDO API")

servicio = ServicioReservasMySQL()

SALAS = [1, 2, 3, 4, 5]

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


# ============================================================
# AUTENTICACIÃ“N
# ============================================================

def get_auth_service(db=Depends(get_db)) -> AuthService:
    return AuthService(db)


def usuario_actual(
    token: str = Depends(oauth2_scheme),
    auth: AuthService = Depends(get_auth_service),
) -> Usuario:
    return auth.obtener_usuario(token)


# ============================================================
# MANEJADORES DE ERRORES
# ============================================================

@app.exception_handler(EmailYaRegistrado)
async def email_ya_registrado(request: Request, exc: EmailYaRegistrado):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": str(exc)},
    )


@app.exception_handler(CredencialesInvalidas)
async def credenciales_invalidas(
    request: Request,
    exc: CredencialesInvalidas,
):
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": str(exc)},
        headers={"WWW-Authenticate": "Bearer"},
    )


@app.exception_handler(TokenInvalido)
async def token_invalido(request: Request, exc: TokenInvalido):
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": str(exc)},
        headers={"WWW-Authenticate": "Bearer"},
    )


@app.exception_handler(ErrorReserva)
async def error_reserva(request: Request, exc: ErrorReserva):
    codigo = status.HTTP_422_UNPROCESSABLE_ENTITY

    if isinstance(exc, ReservaNoExiste):
        codigo = status.HTTP_404_NOT_FOUND
    elif isinstance(exc, (HuecoOcupado, YaCancelada)):
        codigo = status.HTTP_409_CONFLICT

    return JSONResponse(
        status_code=codigo,
        content={"detail": str(exc)},
    )


# ============================================================
# AUTENTICACIÃ“N: REGISTRO, LOGIN Y LOGOUT
# ============================================================

@app.post(
    "/auth/registro",
    response_model=UsuarioOut,
    status_code=status.HTTP_201_CREATED,
)
def registro(
    datos: RegistroIn,
    auth: AuthService = Depends(get_auth_service),
):
    usuario = auth.registrar_usuario(
        datos.email,
        datos.nombre,
        datos.password,
    )

    return UsuarioOut(
        id=usuario.id,
        email=usuario.email,
        nombre=usuario.nombre,
    )


@app.post("/auth/token", response_model=TokenOut)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    auth: AuthService = Depends(get_auth_service),
):
    usuario = auth.autenticar(
        form.username,
        form.password,
    )

    return TokenOut(access_token=crear_token(usuario.id))


@app.get("/auth/yo", response_model=UsuarioOut)
def yo(usuario: Usuario = Depends(usuario_actual)):
    return UsuarioOut(
        id=usuario.id,
        email=usuario.email,
        nombre=usuario.nombre,
    )


@app.post(
    "/auth/logout",
    status_code=status.HTTP_204_NO_CONTENT,
)
def logout(token: str = Depends(oauth2_scheme)):
    revocar_token(token)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# RUTAS PÃšBLICAS
# ============================================================

@app.get("/")
def raiz():
    return {"mensaje": "Bienvenidos a NIDO API"}


@app.get("/health/database")
def salud_base_de_datos(connection=Depends(get_db)):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except pymysql.MySQLError as exc:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        ) from exc

    return {"status": "ok"}


@app.post("/precios", response_model=PrecioOut)
def calcular_precio(datos: PrecioIn):
    try:
        return {
            "precio": servicio.calcular_precio(
                datos.hora_inicio,
                datos.hora_fin,
            )
        }
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc))


@app.get("/salas-libres", response_model=list[int])
def consultar_salas_libres(fecha: date, hora: float):
    validar_hora_reserva(hora)

    minutos_totales = round(hora * 60)

    hora_consulta = (
        datetime.combine(fecha, datetime.min.time())
        + timedelta(minutes=minutos_totales)
    )

    return disponibilidad_salas(
        servicio.listar_reservas(),
        fecha,
        hora_consulta,
        SALAS,
    )


# ============================================================
# API DE RESERVAS: REQUIERE AUTENTICACIÃ“N
# ============================================================

@app.post(
    "/reservas",
    response_model=ReservaOut,
    status_code=status.HTTP_201_CREATED,
)
def crear_reserva(
    datos: ReservaIn,
    usuario: Usuario = Depends(usuario_actual),
):
    try:
        return servicio.crear_reserva(
            datos.sala_id,
            datos.fecha,
            datos.hora_inicio,
            datos.hora_fin,
            datetime.now(),
            SALAS,
            usuario_id=usuario.id,
        )
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc))


@app.get("/reservas", response_model=list[ReservaOut])
def listar_reservas(
    sala_id: int | None = None,
    fecha: date | None = None,
    usuario: Usuario = Depends(usuario_actual),
):
    return servicio.filtrar_reservas(sala_id, fecha, usuario_id=usuario.id)


@app.get("/reservas/{reserva_id}", response_model=ReservaOut)
def obtener_reserva(
    reserva_id: str,
    usuario: Usuario = Depends(usuario_actual),
):
    return servicio.obtener_reserva(reserva_id, usuario_id=usuario.id)


@app.patch("/reservas/{reserva_id}", response_model=ReservaOut)
def modificar_reserva(
    reserva_id: str,
    datos: ReservaUpdateIn,
    usuario: Usuario = Depends(usuario_actual),
):
    actual = servicio.obtener_reserva(reserva_id, usuario_id=usuario.id)
    cambios = datos.model_dump(exclude_unset=True)

    if any(valor is None for valor in cambios.values()):
        raise HTTPException(422, detail="No se admite null")

    try:
        return servicio.modificar_reserva(
            reserva_id,
            cambios.get("sala_id", actual.sala_id),
            cambios.get("fecha", actual.fecha),
            cambios.get("hora_inicio", actual.hora_inicio),
            cambios.get("hora_fin", actual.hora_fin),
            datetime.now(),
            SALAS,
            usuario_id=usuario.id,
        )
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc))


@app.delete("/reservas/{reserva_id}", status_code=204)
def cancelar_reserva(
    reserva_id: str,
    usuario: Usuario = Depends(usuario_actual),
):
    servicio.cancelar_reserva(reserva_id, usuario_id=usuario.id)
    return Response(status_code=204)


@app.get(
    "/salas/{sala_id}/reservas",
    response_model=list[ReservaOut],
)
def consultar_reservas_de_sala(
    sala_id: int,
    fecha: date,
    usuario: Usuario = Depends(usuario_actual),
):
    if sala_id not in SALAS:
        raise HTTPException(422, detail="Sala no vÃ¡lida")

    return reservas_de_sala(
        servicio.listar_reservas(),
        sala_id,
        fecha,
    )
