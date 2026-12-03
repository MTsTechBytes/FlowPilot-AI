"""AutomationRule model matching the existing MySQL automation_rules table."""

from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Enum as SQLEnum, Index, String, func, text, FetchedValue
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.enums import ActionType, ConditionOperator, TriggerType


class AutomationRule(Base):
    """AutomationRule model for the automation_rules table."""

    __tablename__ = "automation_rules"

    # Primary key
    rule_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key"
    )

    # Columns
    user_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("users.user_id", name="fk_ar_user", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        comment="User ID"
    )

    product_id: Mapped[Optional[int]] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("products.product_id", name="fk_ar_product", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=True,
        comment="Product ID"
    )

    rule_name: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
        comment="Rule name"
    )

    trigger_type: Mapped[TriggerType] = mapped_column(
        SQLEnum(
            TriggerType,
            values_callable=lambda x: [e.value for e in x],
            name="trigger_type"
        ),
        server_default=text("'low_stock'"),
        nullable=False,
        comment="Trigger type"
    )

    condition_operator: Mapped[ConditionOperator] = mapped_column(
        SQLEnum(
            ConditionOperator,
            values_callable=lambda x: [e.value for e in x],
            name="condition_operator"
        ),
        server_default=text("'<='"),
        nullable=False,
        comment="Condition operator"
    )

    threshold_value: Mapped[Optional[int]] = mapped_column(
        INTEGER(unsigned=True),
        nullable=True,
        comment="Threshold value"
    )

    action_type: Mapped[ActionType] = mapped_column(
        SQLEnum(
            ActionType,
            values_callable=lambda x: [e.value for e in x],
            name="action_type"
        ),
        server_default=text("'send_notification'"),
        nullable=False,
        comment="Action type"
    )

    is_enabled: Mapped[bool] = mapped_column(
        Boolean,
        server_default=text("1"),
        nullable=False,
        comment="Whether rule is enabled"
    )

    last_executed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
        comment="Last executed at"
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

    # Relationships (one-way, no back_populates to avoid circular imports)
    user: Mapped["User"] = relationship("User", foreign_keys=[user_id])
    product: Mapped[Optional["Product"]] = relationship("Product", foreign_keys=[product_id])

    # Table constraints and indexes
    __table_args__ = (
        CheckConstraint("is_enabled IN (0, 1)", name="chk_ar_is_enabled"),
        CheckConstraint(
            "(trigger_type = 'stock_threshold' AND threshold_value IS NOT NULL) OR "
            "(trigger_type = 'low_stock' AND threshold_value IS NULL)",
            name="chk_ar_threshold_required"
        ),
        Index("idx_ar_user", "user_id"),
        Index("idx_ar_product_enabled", "product_id", "is_enabled"),
        Index("idx_ar_enabled_trigger", "is_enabled", "trigger_type"),
        {"comment": "Automation rules"}
    )

    def __repr__(self) -> str:
        return f"<AutomationRule(rule_id={self.rule_id}, rule_name='{self.rule_name}')>"
