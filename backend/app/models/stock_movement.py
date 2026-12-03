"""StockMovement model matching the existing MySQL stock_movements table."""

from datetime import datetime
from typing import Optional

from sqlalchemy import CheckConstraint, DateTime, Enum as SQLEnum, ForeignKey, Index, String, func, text
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.enums import MovementType


class StockMovement(Base):
    """StockMovement model for the stock_movements table."""

    __tablename__ = "stock_movements"

    # Primary key
    movement_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key"
    )

    # Columns
    product_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("products.product_id", name="fk_sm_product", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        comment="Product ID"
    )

    user_id: Mapped[Optional[int]] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("users.user_id", name="fk_sm_user", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=True,
        comment="User ID"
    )

    sale_id: Mapped[Optional[int]] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("sales.sale_id", name="fk_sm_sale", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=True,
        comment="Sale ID"
    )

    movement_type: Mapped[MovementType] = mapped_column(
        SQLEnum(
            MovementType,
            values_callable=lambda x: [e.value for e in x],
            name="movement_type"
        ),
        nullable=False,
        comment="Movement type"
    )

    quantity_change: Mapped[int] = mapped_column(
        INTEGER(),
        nullable=False,
        comment="Quantity change"
    )

    stock_before: Mapped[int] = mapped_column(
        INTEGER(),
        nullable=False,
        comment="Stock before change"
    )

    stock_after: Mapped[int] = mapped_column(
        INTEGER(),
        nullable=False,
        comment="Stock after change"
    )

    notes: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        comment="Notes"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
        comment="Record creation timestamp"
    )

    # Relationships (one-way, no back_populates to avoid circular imports)
    product: Mapped["Product"] = relationship("Product", foreign_keys=[product_id])
    user: Mapped[Optional["User"]] = relationship("User", foreign_keys=[user_id])
    sale: Mapped[Optional["Sale"]] = relationship("Sale", foreign_keys=[sale_id])

    # Table constraints and indexes
    __table_args__ = (
        CheckConstraint(
            "movement_type IN ('opening_balance','purchase_in','return_in','adjustment_in') AND quantity_change > 0 OR "
            "movement_type IN ('sale_out','adjustment_out') AND quantity_change < 0",
            name="chk_sm_direction"
        ),
        CheckConstraint("stock_after = stock_before + quantity_change", name="chk_sm_balance"),
        CheckConstraint("stock_before >= 0", name="chk_sm_before_nonneg"),
        CheckConstraint("stock_after >= 0", name="chk_sm_after_nonneg"),
        Index("idx_sm_user", "user_id"),
        Index("idx_sm_sale", "sale_id"),
        Index("idx_sm_product_created", "product_id", "created_at"),
        {"comment": "Stock movements"}
    )

    def __repr__(self) -> str:
        return f"<StockMovement(movement_id={self.movement_id}, product_id={self.product_id}, type={self.movement_type.value})>"
