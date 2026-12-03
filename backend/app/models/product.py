"""Product model matching the existing MySQL products table."""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, func, Numeric, String, Text, UniqueConstraint, Index, text, FetchedValue
from sqlalchemy.dialects.mysql import INTEGER, SMALLINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Product(Base):
    """Product model for the products table."""

    __tablename__ = "products"

    # Primary key
    product_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key"
    )

    # Columns
    sku: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="Product SKU"
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        comment="Product name"
    )

    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Product description"
    )

    category_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("categories.category_id", name="fk_products_category", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        comment="Category ID"
    )

    supplier_id: Mapped[Optional[int]] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("suppliers.supplier_id", name="fk_products_supplier", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=True,
        comment="Supplier ID"
    )

    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        comment="Unit price"
    )

    cost_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        server_default=text("0.00"),
        nullable=False,
        comment="Cost price"
    )

    current_stock: Mapped[int] = mapped_column(
        INTEGER(),
        server_default=text("0"),
        nullable=False,
        comment="Current stock level"
    )

    reorder_level: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        server_default=text("10"),
        nullable=False,
        comment="Reorder level"
    )

    lead_time_days: Mapped[int] = mapped_column(
        SMALLINT(unsigned=True),
        server_default=text("7"),
        nullable=False,
        comment="Lead time in days"
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=text("1"),
        nullable=False,
        comment="Whether product is active"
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
    category: Mapped["Category"] = relationship("Category", foreign_keys=[category_id])
    supplier: Mapped[Optional["Supplier"]] = relationship("Supplier", foreign_keys=[supplier_id])

    # Table constraints and indexes
    __table_args__ = (
        UniqueConstraint("sku", name="uq_products_sku"),
        CheckConstraint("unit_price >= 0", name="chk_products_unit_price"),
        CheckConstraint("cost_price >= 0", name="chk_products_cost_price"),
        CheckConstraint("current_stock >= 0", name="chk_products_current_stock"),
        CheckConstraint("is_active IN (0, 1)", name="chk_products_is_active"),
        Index("idx_products_category", "category_id"),
        Index("idx_products_supplier", "supplier_id"),
        Index("idx_products_stock_reorder", "current_stock", "reorder_level"),
        {"comment": "Products"}
    )

    def __repr__(self) -> str:
        return f"<Product(product_id={self.product_id}, sku='{self.sku}', name='{self.name}')>"
