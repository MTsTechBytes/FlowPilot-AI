"""AIPrediction model matching the existing MySQL ai_predictions table."""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Index, Numeric, String, text, func
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AIPrediction(Base):
    """AIPrediction model for the ai_predictions table."""

    __tablename__ = "ai_predictions"

    # Primary key
    prediction_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key"
    )

    # Columns
    product_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("products.product_id", name="fk_ai_product", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        comment="Product ID"
    )

    period_start: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        comment="Period start"
    )

    period_end: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        comment="Period end"
    )

    predicted_demand: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        comment="Predicted demand"
    )

    stockout_risk: Mapped[Decimal] = mapped_column(
        Numeric(5, 4),
        server_default=text("0.0000"),
        nullable=False,
        comment="Stockout risk"
    )

    recommended_restock_qty: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        server_default=text("0"),
        nullable=False,
        comment="Recommended restock quantity"
    )

    stock_at_prediction: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        nullable=False,
        comment="Stock at prediction"
    )

    model_name: Mapped[Optional[str]] = mapped_column(
        String(60),
        nullable=True,
        comment="Model name"
    )

    generated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
        comment="Generated at"
    )

    # Relationships (one-way, no back_populates to avoid circular imports)
    product: Mapped["Product"] = relationship("Product", foreign_keys=[product_id])

    # Table constraints and indexes
    __table_args__ = (
        CheckConstraint("period_end >= period_start", name="chk_ai_period"),
        CheckConstraint("predicted_demand >= 0", name="chk_ai_demand"),
        CheckConstraint("stockout_risk BETWEEN 0 AND 1", name="chk_ai_stockout_risk"),
        Index("idx_ai_product_generated", "product_id", "generated_at"),
        {"comment": "AI predictions"}
    )

    def __repr__(self) -> str:
        return f"<AIPrediction(prediction_id={self.prediction_id}, product_id={self.product_id})>"
