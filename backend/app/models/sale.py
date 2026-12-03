"""Sale model matching the existing MySQL sales table."""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, func, Enum as SQLEnum, Numeric, String, Index, text
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.enums import PaymentMethod, SaleStatus


class Sale(Base):
    """Sale model for the sales table."""

    __tablename__ = "sales"

    # Primary key
    sale_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key"
    )

    # Columns
    user_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("users.user_id", name="fk_sales_user", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        comment="User ID"
    )

    customer_name: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="Customer name"
    )

    sale_date: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
        comment="Sale date"
    )

    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        server_default=text("0.00"),
        nullable=False,
        comment="Total amount"
    )

    payment_method: Mapped[PaymentMethod] = mapped_column(
        SQLEnum(
            PaymentMethod,
            values_callable=lambda x: [e.value for e in x],
            name="payment_method"
        ),
        server_default=text("'cash'"),
        nullable=False,
        comment="Payment method"
    )

    status: Mapped[SaleStatus] = mapped_column(
        SQLEnum(
            SaleStatus,
            values_callable=lambda x: [e.value for e in x],
            name="sale_status"
        ),
        server_default=text("'completed'"),
        nullable=False,
        comment="Sale status"
    )

    notes: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        comment="Notes"
    )

    # Relationships (one-way, no back_populates to avoid circular imports)
    user: Mapped["User"] = relationship("User", foreign_keys=[user_id])

    # Table constraints and indexes
    __table_args__ = (
        CheckConstraint("total_amount >= 0", name="chk_sales_total_amount"),
        Index("idx_sales_user", "user_id"),
        Index("idx_sales_sale_date", "sale_date"),
        Index("idx_sales_status_date", "status", "sale_date"),
        {"comment": "Sales"}
    )

    def __repr__(self) -> str:
        return f"<Sale(sale_id={self.sale_id}, user_id={self.user_id}, total_amount={self.total_amount})>"
