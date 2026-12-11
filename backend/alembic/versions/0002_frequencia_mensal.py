"""Add frequencias_mensais table

Revision ID: 0002_frequencia_mensal
Revises: 0001_initial_schema
Create Date: 2026-12-10
"""
from typing import Sequence, Union

from alembic import op
from app.models.grading import FrequenciaMensal

revision: str = "0002_frequencia_mensal"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    FrequenciaMensal.__table__.create(bind=bind, checkfirst=True)


def downgrade() -> None:
    bind = op.get_bind()
    FrequenciaMensal.__table__.drop(bind=bind, checkfirst=True)
