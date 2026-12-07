from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.autenticacion.aplicacion.recuperacion import (
    restablecer_contrasena,
    solicitar_recuperacion_contrasena,
)
from src.autenticacion.aplicacion.seguridad import (
    DUMMY_PASSWORD_HASH,
    create_token_pair,
    get_current_user,
    revoke_refresh_token,
    rotate_refresh_token,
    verify_password,
)
from src.autenticacion.infraestructura.correo import (
    enviar_email_recuperacion_contrasena,
)
from src.autenticacion.infraestructura.modelos import User
from src.autenticacion.presentacion.esquemas import (
    LoginRequest,
    LoginResponse,
    MensajeAuthResponse,
    RefreshTokenRequest,
    RestablecerContrasenaRequest,
    SolicitarRecuperacionRequest,
    UserResponse,
)
from src.core.config import settings
from src.db.session import get_db
from src.shared.limite_solicitudes.servicio import dependencia_limite_solicitudes

router = APIRouter(prefix="/api/v1/auth", tags=["autenticacion"])
_limite_login = dependencia_limite_solicitudes(
    limite=settings.limite_login,
    segundos_ventana=settings.ventana_login_segundos,
    alcance="auth_login",
)
_limite_recuperacion_contrasena = dependencia_limite_solicitudes(
    limite=settings.limite_recuperacion_contrasena,
    segundos_ventana=settings.ventana_recuperacion_contrasena_segundos,
    alcance="auth_recuperacion_contrasena",
)
_limite_restablecimiento_contrasena = dependencia_limite_solicitudes(
    limite=settings.limite_restablecimiento_contrasena,
    segundos_ventana=settings.ventana_restablecimiento_contrasena_segundos,
    alcance="auth_restablecimiento_contrasena",
)


@router.post(
    "/login",
    response_model=LoginResponse,
    dependencies=[Depends(_limite_login)],
)
def login(
    credentials: LoginRequest,
    session: Session = Depends(get_db),
) -> LoginResponse:
    email = str(credentials.email).strip().lower()
    user = session.scalar(select(User).where(User.email == email))
    password_hash = user.password_hash if user is not None else DUMMY_PASSWORD_HASH
    valid_password = verify_password(credentials.password, password_hash)
    if user is None or not valid_password or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token, refresh_token, expires_in = create_token_pair(session, user)
    session.commit()
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=expires_in,
        user=UserResponse(id=user.id, email=user.email, role=user.role),
    )


@router.post("/refresh", response_model=LoginResponse)
def refresh(
    credentials: RefreshTokenRequest,
    session: Session = Depends(get_db),
) -> LoginResponse:
    user, access_token, refresh_token, expires_in = rotate_refresh_token(
        session,
        credentials.refresh_token,
    )
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=expires_in,
        user=UserResponse(id=user.id, email=user.email, role=user.role),
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    credentials: RefreshTokenRequest,
    session: Session = Depends(get_db),
) -> Response:
    revoke_refresh_token(session, credentials.refresh_token)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/me", response_model=UserResponse)
def current_user(user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse(id=user.id, email=user.email, role=user.role)


@router.post(
    "/recuperar-contrasena",
    response_model=MensajeAuthResponse,
    dependencies=[Depends(_limite_recuperacion_contrasena)],
)
def recuperar_contrasena(
    datos: SolicitarRecuperacionRequest,
    session: Session = Depends(get_db),
) -> MensajeAuthResponse:
    resultado = solicitar_recuperacion_contrasena(session, datos.email)
    session.commit()
    if resultado is not None:
        usuario, codigo, expira_en = resultado
        enviar_email_recuperacion_contrasena(usuario.email, codigo, expira_en)
    return MensajeAuthResponse(
        mensaje=(
            "Si el correo corresponde a una cuenta activa, enviamos un enlace "
            "y un código de recuperación para restablecer la contraseña."
        )
    )


@router.post(
    "/restablecer-contrasena",
    response_model=MensajeAuthResponse,
    dependencies=[Depends(_limite_restablecimiento_contrasena)],
)
def confirmar_restablecimiento_contrasena(
    datos: RestablecerContrasenaRequest,
    session: Session = Depends(get_db),
) -> MensajeAuthResponse:
    restablecer_contrasena(
        session,
        email=datos.email,
        codigo=datos.codigo,
        nueva_contrasena=datos.nueva_contrasena,
    )
    return MensajeAuthResponse(
        mensaje="Contraseña actualizada correctamente. Ya podés iniciar sesión."
    )

