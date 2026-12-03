"""Supplier model matching the existing MySQL suppliers table."""

from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, CheckConstraint, DateTime, func, String, UniqueConstraint, text
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Supplier(Base):
    """Supplier model for the suppliers table."""

    __tablename__ = "suppliers"

    # Primary key
    supplier_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key"
    )

    # Columns
    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        comment="Supplier name"
    )

    contact_person: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="Contact person name"
    )

    email: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        comment="Supplier email"
    )

    phone: Mapped[Optional[str]] = mapped_column(
        String(30),
        nullable=True,
        comment="Supplier phone number"
    )

    address: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        comment="Supplier address"
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=text("1"),
        nullable=False,
        comment="Whether the supplier is active"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
        comment="Record creation timestamp"
    )

    # Relationships to models not yet implemented are omitted.
    # They will be added when the related models are created.

    # Table constraints and indexes
    __table_args__ = (
        # CHECK constraint for is_active (0 or 1)
        CheckConstraint("is_active IN (0, 1)", name="chk_suppliers_is_active"),
        # Explicit unique constraint with matching name from MySQL schema
        UniqueConstraint("name", name="uq_suppliers_name"),
        {"comment": "Product suppliers"}
    )

    def __repr__(self) -> str:
        return f"<Supplier(supplier_id={self.supplier_id}, name='{self.name}')>"