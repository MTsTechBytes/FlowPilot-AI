"""Category model matching the existing MySQL categories table."""

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, func, String, UniqueConstraint
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Category(Base):
    """Category model for the categories table."""

    __tablename__ = "categories"

    # Primary key
    category_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key"
    )

    # Columns
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Category name"
    )

    description: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        comment="Category description"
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
        # Explicit unique constraint with matching name from MySQL schema
        UniqueConstraint("name", name="uq_categories_name"),
        {"comment": "Product categories"}
    )

    def __repr__(self) -> str:
        return f"<Category(category_id={self.category_id}, name='{self.name}')>"