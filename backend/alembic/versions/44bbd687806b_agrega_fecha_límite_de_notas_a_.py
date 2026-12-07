"""agrega fecha límite de notas a seminarios

Revision ID: 44bbd687806b
Revises: d2b6c8f14a90
Create Date: 2026-11-24 12:58:26.864949

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '44bbd687806b'
down_revision: Union[str, Sequence[str], None] = 'd2b6c8f14a90'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        'seminarios',
        sa.Column('fecha_limite_notas', sa.DateTime(timezone=True), nullable=True),
        schema='postgrados',
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('seminarios', 'fecha_limite_notas', schema='postgrados')
