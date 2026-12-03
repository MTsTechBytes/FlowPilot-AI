"""SaleItem model matching the existing MySQL sale_items table."""

from decimal import Decimal
from typing import Optional

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, Index, UniqueConstraint
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class SaleItem(Base):
    """SaleItem model for the sale_items table."""

    __tablename__ = "sale_items"

    # Primary key
    sale_item_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Primary key"
    )

    # Columns
    sale_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("sales.sale_id", name="fk_sale_items_sale", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Sale ID"
    )

    product_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("products.product_id", name="fk_sale_items_product", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        comment="Product ID"
    )

    quantity: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        nullable=False,
        comment="Quantity"
    )

    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        comment="Unit price"
    )

    # Relationships (one-way, no back_populates to avoid circular imports)
    sale: Mapped["Sale"] = relationship("Sale", foreign_keys=[sale_id])
    product: Mapped["Product"] = relationship("Product", foreign_keys=[product_id])

    # Table constraints and indexes
    __table_args__ = (
        UniqueConstraint("sale_id", "product_id", name="uq_sale_items_sale_product"),
        CheckConstraint("quantity > 0", name="chk_sale_items_quantity"),
        CheckConstraint("unit_price >= 0", name="chk_sale_items_unit_price"),
        Index("idx_sale_items_product", "product_id"),
        {"comment": "Sale items"}
    )

    def __repr__(self) -> str:
        return f"<SaleItem(sale_item_id={self.sale_item_id}, sale_id={self.sale_id}, product_id={self.product_id})>"
