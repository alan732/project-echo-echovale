"""Expansion schema migration for Features 26-45 (42 new normalized tables).

Revision ID: 0002_expansion_26_45
Revises: 0001_initial
Create Date: 2026-12-26
"""
from __future__ import annotations

from alembic import op
from app.database.base import Base
from app.database import models, expansion_models  # noqa: F401

revision = "0002_expansion_26_45"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    # Safe non-destructive downgrade notes: drop only expansion tables if explicitly requested
    pass
