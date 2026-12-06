import asyncio
from logging.config import fileConfig

from sqlalchemy import pool, text
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# Nuestra conexión y TODAS las tablas: cada orm_models se importa para que Alembic las vea
import src.carga_academica.infrastructure.orm_models  # noqa: F401
import src.gestion_documental.infrastructure.orm_models  # noqa: F401
import src.inscripcion.infrastructure.orm_models  # noqa: F401
import src.seguimiento_graduacion.infrastructure.orm_models  # noqa: F401
import src.acceso.models  # noqa: F401
import src.shared.auth.orm_models  # noqa: F401
from src.shared.database.connection import DATABASE_URL, DB_SCHEMA, Base

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# La URL sale del .env (la misma que usa el backend), no del alembic.ini
config.set_main_option("sqlalchemy.url", DATABASE_URL.replace("%", "%%"))

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
target_metadata = Base.metadata


def _solo_compara() -> bool:
    """True para `alembic check` y `alembic revision` (autogenerate).

    En esos comandos no se ejecutan migraciones, solo se compara el modelo
    contra la base. Con `postgrados` en el search_path, Postgres omite el
    schema al reflejar las FK y Alembic las ve distintas a las del modelo
    (que sí declaran schema). Por eso, para comparar, NO se toca el search_path.

    Se detecta por CLI (config.cmd_opts). Si se invoca `command.check(cfg)`
    desde código, cmd_opts es None y se aplica el search_path como siempre.
    """
    cmd = getattr(config.cmd_opts, "cmd", None)
    return bool(cmd) and cmd[0].__name__ in {"check", "revision"}


def _incluir_nombre(name, type_, parents) -> bool:
    # Solo comparamos el esquema de la app (y el por defecto); evita que
    # detecte tablas existentes como nuevas.
    return type_ != "schema" or name in (DB_SCHEMA, None)


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode (alembic upgrade --sql).

    Replica las opciones del modo online para que el SQL generado sea
    consistente: alembic_version en postgrados y search_path con postgrados,
    porque varias migraciones antiguas usan tablas sin `schema=`.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_schemas=True,
        include_name=_incluir_nombre,
        version_table_schema=DB_SCHEMA,
    )

    with context.begin_transaction():
        context.execute(f"CREATE SCHEMA IF NOT EXISTS {DB_SCHEMA}")
        context.execute(f"SET search_path TO {DB_SCHEMA}, public")
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    # Alembic no crea el esquema solo: lo creamos antes de las tablas
    connection.execute(text(f"CREATE SCHEMA IF NOT EXISTS {DB_SCHEMA}"))
    connection.commit()
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        include_schemas=True,  # compara también los esquemas que no son public
        include_name=_incluir_nombre,
        version_table_schema=DB_SCHEMA,  # alembic_version también va en postgrados
    )
    with context.begin_transaction():
        # Las migraciones antiguas tienen operaciones sin `schema=`: al
        # ejecutarlas necesitan postgrados en el search_path. Al comparar
        # (check / autogenerate) no hay que setearlo (ver _solo_compara).
        if not _solo_compara():
            connection.execute(
                text("SELECT set_config('search_path', quote_ident(:schema) || ', public', true)"),
                {"schema": DB_SCHEMA},
            )
        context.run_migrations()


async def run_async_migrations() -> None:
    """In this scenario we need to create an Engine
    and associate a connection with the context.

    """

    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""

    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
