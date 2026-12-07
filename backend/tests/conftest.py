import os
from collections.abc import Generator
from dataclasses import dataclass
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine, make_url
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool
from sqlalchemy.schema import CreateSchema, DropSchema

from src.db.base import Base


@dataclass(frozen=True)
class EntornoPostgres:
    url: str
    esquema: str
    motor: Engine


@pytest.fixture
def postgres() -> Generator[EntornoPostgres, None, None]:
    url_pruebas = os.environ.get("TEST_DATABASE_URL")
    if not url_pruebas:
        pytest.skip("TEST_DATABASE_URL no está definida")

    url = make_url(url_pruebas)
    if url.get_backend_name() != "postgresql":
        pytest.fail("TEST_DATABASE_URL debe apuntar a PostgreSQL")

    motor_administracion = create_engine(url, poolclass=NullPool)
    esquema = f"prueba_{uuid4().hex}"
    url_aislada = url.set(
        query={
            **url.query,
            "options": f"-csearch_path={esquema}",
        }
    )
    motor = create_engine(url_aislada, poolclass=NullPool)

    with motor_administracion.begin() as conexion:
        conexion.execute(CreateSchema(esquema))
    try:
        yield EntornoPostgres(
            url=url_aislada.render_as_string(hide_password=False),
            esquema=esquema,
            motor=motor,
        )
    finally:
        motor.dispose()
        with motor_administracion.begin() as conexion:
            conexion.execute(DropSchema(esquema, cascade=True))
        motor_administracion.dispose()


@pytest.fixture
def sesion_postgres(postgres: EntornoPostgres) -> Generator[Session, None, None]:
    Base.metadata.create_all(postgres.motor)
    with Session(postgres.motor) as sesion:
        yield sesion
