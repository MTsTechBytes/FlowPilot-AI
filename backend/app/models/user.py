"""User model matching the existing MySQL users table."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, DateTime, func, String, Enum as SQLEnum, UniqueConstraint, text, FetchedValue
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.enums import UserRole


class User(Base):
    """User model for the users table."""

    __tablename__ = "users"

    # Primary key
    user_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key"
    )

    # Columns
    full_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="User's full name"
    )

    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="User's email address"
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Hashed password"
    )

    role: Mapped[UserRole] = mapped_column(
        SQLEnum(
            UserRole,
            values_callable=lambda x: [e.value for e in x],
            name="user_role"
        ),
        server_default=text("'staff'"),
        nullable=False,
        comment="User role: admin, manager, or staff"
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=text("1"),
        nullable=False,
        comment="Whether the user account is active"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
        comment="Record creation timestamp"
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        server_onupdate=FetchedValue(),
        nullable=False,
        comment="Record last update timestamp"
    )

    # Relationships to models not yet implemented are omitted.
    # They will be added when the related models are created.

    # Table constraints and indexes
    __table_args__ = (
        # CHECK constraint for is_active (0 or 1)
        CheckConstraint("is_active IN (0, 1)", name="chk_users_is_active"),
        # Explicit unique constraint with matching name from MySQL schema
        UniqueConstraint("email", name="uq_users_email"),
        {"comment": "User accounts for authentication and authorization"}
    )

    def __repr__(self) -> str:
        return f"<User(user_id={self.user_id}, email='{self.email}', role={self.role.value})>"