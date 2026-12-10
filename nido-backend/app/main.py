from fastapi import Depends, FastAPI, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr

from app.auth import AuthService, crear_token
from app.errors import CredencialesInvalidas, EmailYaRegistrado, TokenInvalido
from app.model import Usuario

app = FastAPI()

auth_service = AuthService()

# Le dice a FastAPI de dónde sale el token.
# El cliente enviará: Authorization: Bearer <token>
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")



# Esquemas

class RegistroIn(BaseModel):
    email: EmailStr
    nombre: str
    password: str


class UsuarioOut(BaseModel):
    id: str
    email: str
    nombre: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"



# Dependencia: usuario autenticado

def usuario_actual(token: str = Depends(oauth2_scheme)) -> Usuario:
    # oauth2_scheme ya extrae el token del header.
    # Nosotros comprobamos la firma y la caducidad.
    return auth_service.obtener_usuario(token)


# ----------------------------------------------------------------------
# Errores de autenticación
# ----------------------------------------------------------------------
@app.exception_handler(EmailYaRegistrado)
def _(request, exc):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": str(exc)},
    )


@app.exception_handler(CredencialesInvalidas)
def _(request, exc):
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": str(exc)},
        headers={"WWW-Authenticate": "Bearer"},
    )


@app.exception_handler(TokenInvalido)
def _(request, exc):
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": str(exc)},
        headers={"WWW-Authenticate": "Bearer"},
    )



# Rutas

@app.post("/auth/registro", response_model=UsuarioOut, status_code=201)
def registro(datos: RegistroIn):
    usuario = auth_service.registrar_usuario(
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
def login(form: OAuth2PasswordRequestForm = Depends()):
    # OAuth2PasswordRequestForm envía "username" y "password".
    # Usamos username como email.
    usuario = auth_service.autenticar(form.username, form.password)

    return TokenOut(access_token=crear_token(usuario.id))


@app.get("/auth/yo", response_model=UsuarioOut)
def yo(usuario: Usuario = Depends(usuario_actual)):
    # Ruta protegida: si no hay token válido, devuelve 401.
    return UsuarioOut(
        id=usuario.id,
        email=usuario.email,
        nombre=usuario.nombre,
    )