import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.autenticacion.aplicacion.seguridad import hash_password
from src.autenticacion.infraestructura.modelos import (
    AuthRefreshSession,
    TokenRecuperacionContrasena,
    User,
)
from src.shared.auditoria.servicio import registrar_evento_auditoria

DURACION_CODIGO_RECUPERACION = timedelta(minutes=30)
_ALFABETO_CODIGO = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"


def _normalizar_utc(valor: datetime) -> datetime:
    if valor.tzinfo is None:
        return valor.replace(tzinfo=timezone.utc)
    return valor.astimezone(timezone.utc)


def generar_codigo_recuperacion() -> str:
    parte_1 = "".join(secrets.choice(_ALFABETO_CODIGO) for _ in range(4))
    parte_2 = "".join(secrets.choice(_ALFABETO_CODIGO) for _ in range(4))
    return f"{parte_1}-{parte_2}"


def _hash_codigo(codigo: str) -> str:
    return hashlib.sha256(codigo.strip().upper().encode("ascii")).hexdigest()


def solicitar_recuperacion_contrasena(
    session: Session,
    email: str,
    ahora: datetime | None = None,
) -> tuple[User, str, datetime] | None:
    momento = _normalizar_utc(ahora or datetime.now(timezone.utc))
    email_normalizado = email.strip().lower()
    usuario = session.scalar(
        select(User).where(User.email == email_normalizado, User.is_active.is_(True))
    )
    if usuario is None:
        return None

    # Invalidar códigos previos pendientes del mismo usuario
    tokens_previos = session.scalars(
        select(TokenRecuperacionContrasena).where(
            TokenRecuperacionContrasena.user_id == usuario.id,
            TokenRecuperacionContrasena.usado_en.is_(None),
        )
    )
    for token_previo in tokens_previos:
        token_previo.usado_en = momento

    codigo = generar_codigo_recuperacion()
    expira_en = momento + DURACION_CODIGO_RECUPERACION
    session.add(
        TokenRecuperacionContrasena(
            user_id=usuario.id,
            codigo_hash=_hash_codigo(codigo),
            expira_en=expira_en,
        )
    )
    registrar_evento_auditoria(
        session,
        accion="auth.recuperacion_solicitada",
        tipo_recurso="usuario",
        id_recurso=usuario.id,
        id_actor=usuario.id,
        rol_actor=usuario.role,
        detalles={"expira_en": expira_en.isoformat()},
    )
    return usuario, codigo, expira_en


def restablecer_contrasena(
    session: Session,
    email: str,
    codigo: str,
    nueva_contrasena: str,
    ahora: datetime | None = None,
) -> User:
    momento = _normalizar_utc(ahora or datetime.now(timezone.utc))
    email_normalizado = email.strip().lower()
    error_invalido = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="El código de recuperación es inválido o venció.",
    )

    try:
        codigo_hash = _hash_codigo(codigo)
    except UnicodeEncodeError as exc:
        raise error_invalido from exc

    usuario = session.scalar(
        select(User).where(User.email == email_normalizado, User.is_active.is_(True))
    )
    if usuario is None:
        raise error_invalido

    registro = session.scalar(
        select(TokenRecuperacionContrasena).where(
            TokenRecuperacionContrasena.user_id == usuario.id,
            TokenRecuperacionContrasena.codigo_hash == codigo_hash,
            TokenRecuperacionContrasena.usado_en.is_(None),
        )
    )
    if registro is None or not hmac.compare_digest(registro.codigo_hash, codigo_hash):
        raise error_invalido

    if _normalizar_utc(registro.expira_en) <= momento:
        raise error_invalido

    usuario.password_hash = hash_password(nueva_contrasena)
    registro.usado_en = momento

    # Revocar todas las sesiones activas al cambiar la contraseña
    sesiones_activas = session.scalars(
        select(AuthRefreshSession).where(
            AuthRefreshSession.user_id == usuario.id,
            AuthRefreshSession.revoked_at.is_(None),
        )
    )
    for sesion_auth in sesiones_activas:
        sesion_auth.revoked_at = momento

    registrar_evento_auditoria(
        session,
        accion="auth.contrasena_restablecida",
        tipo_recurso="usuario",
        id_recurso=usuario.id,
        id_actor=usuario.id,
        rol_actor=usuario.role,
    )
    session.commit()
    return usuario
