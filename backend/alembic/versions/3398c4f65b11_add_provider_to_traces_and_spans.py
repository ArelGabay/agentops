"""add provider to traces and spans

Revision ID: 3398c4f65b11
Revises: 88c539d0a968
Create Date: 2026-07-06 00:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "3398c4f65b11"
down_revision: Union[str, Sequence[str], None] = "88c539d0a968"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("traces", sa.Column("provider", sa.String(length=50), nullable=True))
    op.add_column("spans", sa.Column("provider", sa.String(length=50), nullable=True))


def downgrade() -> None:
    op.drop_column("spans", "provider")
    op.drop_column("traces", "provider")
