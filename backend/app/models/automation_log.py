"""AutomationLog model matching the existing MySQL automation_logs table."""

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Enum as SQLEnum, ForeignKey, Index, String, func
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.enums import LogStatus


class AutomationLog(Base):
    """AutomationLog model for the automation_logs table."""

    __tablename__ = "automation_logs"

    # Primary key
    log_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key"
    )

    # Columns
    rule_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("automation_rules.rule_id", name="fk_al_rule", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        comment="Rule ID"
    )

    product_id: Mapped[Optional[int]] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("products.product_id", name="fk_al_product", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Product ID"
    )

    executed_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
        comment="Executed at"
    )

    status: Mapped[LogStatus] = mapped_column(
        SQLEnum(
            LogStatus,
            values_callable=lambda x: [e.value for e in x],
            name="log_status"
        ),
        nullable=False,
        comment="Status"
    )

    stock_level_at_trigger: Mapped[Optional[int]] = mapped_column(
        INTEGER(unsigned=True),
        nullable=True,
        comment="Stock level at trigger"
    )

    message: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        comment="Message"
    )

    # Relationships (one-way, no back_populates to avoid circular imports)
    rule: Mapped["AutomationRule"] = relationship("AutomationRule", foreign_keys=[rule_id])
    product: Mapped[Optional["Product"]] = relationship("Product", foreign_keys=[product_id])

    # Table constraints and indexes
    __table_args__ = (
        Index("idx_al_rule_executed", "rule_id", "executed_at"),
        Index("idx_al_product_executed", "product_id", "executed_at"),
        Index("idx_al_status_executed", "status", "executed_at"),
        {"comment": "Automation logs"}
    )

    def __repr__(self) -> str:
        return f"<AutomationLog(log_id={self.log_id}, rule_id={self.rule_id}, status={self.status.value})>"
