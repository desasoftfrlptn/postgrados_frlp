"""Ajusta índices: quita redundantes, corrige el parcial y agrega los faltantes.

Revision ID: a91e4c3b7d52
Revises: 76b2c13de041

- Quita ix_postgrados_asistencias_clase_id (cubierto por uq_asistencia_clase_legajo).
- Quita ix_postgrados_inscripciones_seminario_seminario_id (cubierto por uq_inscripcion_seminario).
- Rehace idx_legajos_semaforo_rojo: antes indexaba `semaforo` con WHERE semaforo = 'ROJO'
  (todas las filas con el mismo valor); ahora indexa cohorte_id con ese predicado.
- Agrega índice en enlaces_acceso.periodo_id (FK con ON DELETE SET NULL).
- Agrega índice en limites_solicitud.window_start (limpieza de ventanas vencidas).

Recordar ajustar los modelos (quitar index=True de las columnas cubiertas por los
unique, y actualizar el Index parcial) para que `alembic check` quede limpio.
"""
from alembic import op
import sqlalchemy as sa

revision = "a91e4c3b7d52"
down_revision = "76b2c13de041"
branch_labels = None
depends_on = None

SCHEMA = "postgrados"


def upgrade() -> None:
    # Redundantes: el prefijo del unique compuesto ya cubre estas columnas.
    op.drop_index(
        "ix_postgrados_asistencias_clase_id",
        table_name="asistencias", schema=SCHEMA,
    )
    op.drop_index(
        "ix_postgrados_inscripciones_seminario_seminario_id",
        table_name="inscripciones_seminario", schema=SCHEMA,
    )

    # Parcial de semáforo rojo: indexar una columna útil, no la del predicado.
    op.drop_index(
        "idx_legajos_semaforo_rojo",
        table_name="legajos", schema=SCHEMA,
        postgresql_where=sa.text("semaforo = 'ROJO'"),
    )
    op.create_index(
        "idx_legajos_semaforo_rojo", "legajos", ["cohorte_id"],
        unique=False, schema=SCHEMA,
        postgresql_where=sa.text("semaforo = 'ROJO'"),
    )

    # FKs / columnas de limpieza sin índice.
    op.create_index(
        "ix_postgrados_enlaces_acceso_periodo_id", "enlaces_acceso", ["periodo_id"],
        unique=False, schema=SCHEMA,
    )
    op.create_index(
        "ix_postgrados_limites_solicitud_window_start", "limites_solicitud", ["window_start"],
        unique=False, schema=SCHEMA,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_postgrados_limites_solicitud_window_start",
        table_name="limites_solicitud", schema=SCHEMA,
    )
    op.drop_index(
        "ix_postgrados_enlaces_acceso_periodo_id",
        table_name="enlaces_acceso", schema=SCHEMA,
    )

    op.drop_index(
        "idx_legajos_semaforo_rojo",
        table_name="legajos", schema=SCHEMA,
        postgresql_where=sa.text("semaforo = 'ROJO'"),
    )
    op.create_index(
        "idx_legajos_semaforo_rojo", "legajos", ["semaforo"],
        unique=False, schema=SCHEMA,
        postgresql_where=sa.text("semaforo = 'ROJO'"),
    )

    op.create_index(
        "ix_postgrados_inscripciones_seminario_seminario_id",
        "inscripciones_seminario", ["seminario_id"], unique=False, schema=SCHEMA,
    )
    op.create_index(
        "ix_postgrados_asistencias_clase_id",
        "asistencias", ["clase_id"], unique=False, schema=SCHEMA,
    )
