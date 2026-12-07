from collections.abc import Generator
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path
import re

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.orm import Session

from main import app
from src.autenticacion.aplicacion.seguridad import hash_password
from src.autenticacion.infraestructura.modelos import (
    AuthRefreshSession,
    TokenRecuperacionContrasena,
    User,
)
from src.core.config import settings
from src.db.base import Base
from src.db.session import get_db
from src.shared.auditoria.modelos import EventoAuditoria


@pytest.fixture
def cliente_recuperacion(
    tmp_path: Path,
) -> Generator[tuple[TestClient, Session, User, User], None, None]:
    motor = create_engine(f"sqlite:///{tmp_path / 'recuperacion.db'}")
    Base.metadata.create_all(motor)
    sesion = Session(motor)
    usuario_activo = User(
        email="coordinador@example.com",
        password_hash=hash_password("Inicial123!"),
        role="COORDINADOR",
        is_active=True,
    )
    usuario_inactivo = User(
        email="inactivo@example.com",
        password_hash=hash_password("Inactivo123!"),
        role="CPR",
        is_active=False,
    )
    sesion.add_all((usuario_activo, usuario_inactivo))
    sesion.commit()

    def override_get_db() -> Generator[Session, None, None]:
        yield sesion

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, sesion, usuario_activo, usuario_inactivo
    app.dependency_overrides.clear()
    sesion.close()
    motor.dispose()


def _extraer_codigo_de_correo(mensaje: EmailMessage) -> str:
    texto = mensaje.get_body(preferencelist=("plain",)).get_content()
    coincidencia = re.search(r"código de recuperación es:\s*([A-Z0-9]{4}-[A-Z0-9]{4})", texto)
    assert coincidencia is not None, f"No se encontró el código en el correo:\n{texto}"
    return coincidencia.group(1)


def test_flujo_completo_recuperacion_y_revocacion_de_sesiones(
    cliente_recuperacion: tuple[TestClient, Session, User, User],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client, sesion, usuario, _ = cliente_recuperacion
    correos: list[EmailMessage] = []
    monkeypatch.setattr(
        "src.autenticacion.infraestructura.correo.enviar_mensaje_correo",
        correos.append,
    )

    # Iniciar sesión para verificar que luego se revoca el refresh token
    login_previo = client.post(
        "/api/v1/auth/login",
        json={"email": usuario.email, "password": "Inicial123!"},
    )
    assert login_previo.status_code == 200
    refresh_previo = login_previo.json()["refresh_token"]

    # 1. Solicitar recuperación
    solicitud = client.post(
        "/api/v1/auth/recuperar-contrasena",
        json={"email": usuario.email},
    )
    assert solicitud.status_code == 200
    assert len(correos) == 1
    correo = correos[0]
    assert correo["To"] == usuario.email
    codigo = _extraer_codigo_de_correo(correo)

    html = correo.get_body(preferencelist=("html",)).get_content()
    assert "/restablecer-contrasena?" in html
    assert codigo in html

    # Verificar que en BD se almacena el hash y no el código en texto plano
    token_bd = sesion.scalar(
        select(TokenRecuperacionContrasena).where(
            TokenRecuperacionContrasena.user_id == usuario.id
        )
    )
    assert token_bd is not None
    assert token_bd.codigo_hash != codigo
    assert token_bd.usado_en is None

    # 2. Restablecer contraseña con el código recibido (case-insensitive)
    restablecer = client.post(
        "/api/v1/auth/restablecer-contrasena",
        json={
            "email": usuario.email,
            "codigo": codigo.lower(),
            "nueva_contrasena": "NuevaClave456!",
        },
    )
    assert restablecer.status_code == 200

    # 3. Contraseña anterior rechazada, nueva aceptada
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": usuario.email, "password": "Inicial123!"},
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": usuario.email, "password": "NuevaClave456!"},
        ).status_code
        == 200
    )

    # 4. Refresh token previo revocado y código no reutilizable
    assert (
        client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_previo}).status_code
        == 401
    )
    assert (
        client.post(
            "/api/v1/auth/restablecer-contrasena",
            json={
                "email": usuario.email,
                "codigo": codigo,
                "nueva_contrasena": "OtraClave789!",
            },
        ).status_code
        == 400
    )

    sesiones_rev = list(
        sesion.scalars(
            select(AuthRefreshSession).where(
                AuthRefreshSession.user_id == usuario.id,
                AuthRefreshSession.revoked_at.is_not(None),
            )
        )
    )
    assert len(sesiones_rev) >= 1

    acciones = list(sesion.scalars(select(EventoAuditoria.accion)))
    assert "auth.recuperacion_solicitada" in acciones
    assert "auth.contrasena_restablecida" in acciones


def test_recuperacion_no_enumera_cuentas_inexistentes_ni_inactivas(
    cliente_recuperacion: tuple[TestClient, Session, User, User],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client, _, usuario_activo, usuario_inactivo = cliente_recuperacion
    correos: list[EmailMessage] = []
    monkeypatch.setattr(
        "src.autenticacion.infraestructura.correo.enviar_mensaje_correo",
        correos.append,
    )

    resp_inexistente = client.post(
        "/api/v1/auth/recuperar-contrasena",
        json={"email": "no-existe@example.com"},
    )
    resp_inactivo = client.post(
        "/api/v1/auth/recuperar-contrasena",
        json={"email": usuario_inactivo.email},
    )
    assert resp_inexistente.status_code == 200
    assert resp_inactivo.status_code == 200
    assert len(correos) == 0

    resp_activo = client.post(
        "/api/v1/auth/recuperar-contrasena",
        json={"email": usuario_activo.email},
    )
    assert resp_activo.status_code == 200
    assert resp_inexistente.json() == resp_inactivo.json() == resp_activo.json()
    assert len(correos) == 1


def test_recuperacion_rechaza_el_exceso_por_ip(
    cliente_recuperacion: tuple[TestClient, Session, User, User],
) -> None:
    client, _, usuario, _ = cliente_recuperacion
    respuestas = [
        client.post(
            "/api/v1/auth/recuperar-contrasena",
            json={"email": usuario.email},
        )
        for _ in range(5)
    ]

    assert all(respuesta.status_code == 200 for respuesta in respuestas)
    limitada = client.post(
        "/api/v1/auth/recuperar-contrasena",
        json={"email": usuario.email},
    )
    assert limitada.status_code == 429
    assert limitada.json()["detail"].startswith("Se alcanzó el límite")
    assert 1 <= int(limitada.headers["Retry-After"]) <= 3600


def test_restablecimiento_rechaza_el_exceso_por_ip(
    cliente_recuperacion: tuple[TestClient, Session, User, User],
) -> None:
    client, _, usuario, _ = cliente_recuperacion
    respuestas = [
        client.post(
            "/api/v1/auth/restablecer-contrasena",
            json={
                "email": usuario.email,
                "codigo": "CODI-GOIN",
                "nueva_contrasena": "Valida1234!",
            },
        )
        for _ in range(5)
    ]

    assert all(respuesta.status_code == 400 for respuesta in respuestas)
    limitada = client.post(
        "/api/v1/auth/restablecer-contrasena",
        json={
            "email": usuario.email,
            "codigo": "CODI-GOIN",
            "nueva_contrasena": "Valida1234!",
        },
    )
    assert limitada.status_code == 429
    assert limitada.json()["detail"].startswith("Se alcanzó el límite")
    assert 1 <= int(limitada.headers["Retry-After"]) <= 3600


def test_rechaza_codigo_vencido_reemplazado_o_contrasena_debil(
    cliente_recuperacion: tuple[TestClient, Session, User, User],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client, sesion, usuario, _ = cliente_recuperacion
    correos: list[EmailMessage] = []
    monkeypatch.setattr(
        "src.autenticacion.infraestructura.correo.enviar_mensaje_correo",
        correos.append,
    )

    client.post("/api/v1/auth/recuperar-contrasena", json={"email": usuario.email})
    primer_codigo = _extraer_codigo_de_correo(correos[0])

    # Solicitar un segundo código invalida el primero
    client.post("/api/v1/auth/recuperar-contrasena", json={"email": usuario.email})
    segundo_codigo = _extraer_codigo_de_correo(correos[1])
    assert primer_codigo != segundo_codigo

    assert (
        client.post(
            "/api/v1/auth/restablecer-contrasena",
            json={
                "email": usuario.email,
                "codigo": primer_codigo,
                "nueva_contrasena": "Valida1234!",
            },
        ).status_code
        == 400
    )

    # Contraseña sin dígitos -> 422
    assert (
        client.post(
            "/api/v1/auth/restablecer-contrasena",
            json={
                "email": usuario.email,
                "codigo": segundo_codigo,
                "nueva_contrasena": "SoloLetrasSinNumeros",
            },
        ).status_code
        == 422
    )

    # Expirar manualmente el segundo código -> 400
    token_activo = sesion.scalar(
        select(TokenRecuperacionContrasena).where(
            TokenRecuperacionContrasena.user_id == usuario.id,
            TokenRecuperacionContrasena.usado_en.is_(None),
        )
    )
    assert token_activo is not None
    token_activo.expira_en = datetime.now(timezone.utc) - timedelta(minutes=1)
    sesion.commit()

    assert (
        client.post(
            "/api/v1/auth/restablecer-contrasena",
            json={
                "email": usuario.email,
                "codigo": segundo_codigo,
                "nueva_contrasena": "Valida1234!",
            },
        ).status_code
        == 400
    )


def test_migracion_recuperacion_contrasena_upgrade_y_downgrade(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    url = f"sqlite:///{tmp_path / 'migracion_recuperacion.db'}"
    motor = create_engine(url)
    with motor.begin() as conexion:
        conexion.execute(text("CREATE TABLE usuarios (id CHAR(32) PRIMARY KEY)"))
        conexion.execute(text("CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL)"))
        conexion.execute(text("INSERT INTO alembic_version VALUES ('20261117_0012')"))

    carpeta_backend = Path(__file__).resolve().parents[1]
    configuracion = Config(str(carpeta_backend / "alembic.ini"))
    configuracion.set_main_option("script_location", str(carpeta_backend / "alembic"))
    monkeypatch.setattr(settings, "database_url", url)

    command.upgrade(configuracion, "20261206_0013")
    inspector = inspect(motor)
    assert "tokens_recuperacion_contrasena" in inspector.get_table_names()
    with motor.connect() as conexion:
        assert conexion.scalar(text("SELECT version_num FROM alembic_version")) == "20261206_0013"

    command.downgrade(configuracion, "20261117_0012")
    assert "tokens_recuperacion_contrasena" not in inspect(motor).get_table_names()
    motor.dispose()
