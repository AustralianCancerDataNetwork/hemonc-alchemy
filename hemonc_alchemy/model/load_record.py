"""The record a bootstrap writes about the snapshot it loaded."""

from __future__ import annotations

from datetime import date, datetime

import sqlalchemy as sa
import sqlalchemy.orm as so

from .base import Base


class LoadRecord(Base):
    """One row identifying the HemOncKB snapshot and build behind this database."""

    __tablename__ = "load_record"
    __table_args__ = ({"schema": "primary"},)

    id: so.Mapped[int] = so.mapped_column(
        sa.Integer, primary_key=True, autoincrement=False
    )
    loaded_at: so.Mapped[datetime] = so.mapped_column(sa.DateTime, nullable=False)
    alchemy_version: so.Mapped[str] = so.mapped_column(sa.String(64), nullable=False)
    kb_version: so.Mapped[str | None] = so.mapped_column(sa.String(64), nullable=True)
    kb_change_log_date: so.Mapped[date | None] = so.mapped_column(
        sa.Date, nullable=True
    )
    source_sha256: so.Mapped[str] = so.mapped_column(sa.String(64), nullable=False)
    source_tables: so.Mapped[int] = so.mapped_column(sa.Integer, nullable=False)


__all__ = ["LoadRecord"]
