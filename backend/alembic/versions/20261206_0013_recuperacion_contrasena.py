"""Agregar tabla de tokens de recuperacion de contrasena.

Revision ID: 20261206_0013
Revises: 20261117_0012
Create Date: 2026-12-06
"""

import sqlalchemy as sa
from alembic import op

revision = "20261206_0013"
down_revision = "20261117_0012"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "tokens_recuperacion_contrasena",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("codigo_hash", sa.String(length=64), nullable=False),
        sa.Column("expira_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("usado_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "creado_en",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["usuarios.id"], ondelete="CASCADE"
        ),
        sa.UniqueConstraint("codigo_hash", name="uq_tokens_recuperacion_codigo_hash"),
    )
    op.create_index(
        "ix_tokens_recuperacion_user_id",
        "tokens_recuperacion_contrasena",
        ["user_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_tokens_recuperacion_user_id",
        table_name="tokens_recuperacion_contrasena",
    )
    op.drop_table("tokens_recuperacion_contrasena")
