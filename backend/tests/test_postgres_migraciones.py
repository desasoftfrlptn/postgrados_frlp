from pathlib import Path

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import inspect

from src.core.config import settings
from src.db.base import Base
from tests.conftest import EntornoPostgres

pytestmark = pytest.mark.postgres


def test_migraciones_dejan_el_esquema_igual_a_los_modelos(
    postgres: EntornoPostgres,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    carpeta_backend = Path(__file__).resolve().parents[1]
    configuracion = Config(str(carpeta_backend / "alembic.ini"))
    configuracion.set_main_option(
        "script_location",
        str(carpeta_backend / "alembic"),
    )
    monkeypatch.setattr(settings, "database_url", postgres.url)

    command.upgrade(configuracion, "head")

    inspector = inspect(postgres.motor)
    assert set(Base.metadata.tables) <= set(
        inspector.get_table_names(schema=postgres.esquema)
    )
    with postgres.motor.connect() as conexion:
        contexto = MigrationContext.configure(
            conexion,
            opts={"compare_type": True, "compare_server_default": True},
        )
        diferencias = compare_metadata(contexto, Base.metadata)

    assert diferencias == []
