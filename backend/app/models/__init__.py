"""Models package - SQLAlchemy ORM models for FlowPilot AI."""

from app.models.enums import (
    UserRole,
    PaymentMethod,
    SaleStatus,
    MovementType,
    TriggerType,
    ConditionOperator,
    ActionType,
    LogStatus,
)

from app.models.user import User
from app.models.category import Category
from app.models.supplier import Supplier
from app.models.product import Product
from app.models.sale import Sale
from app.models.sale_item import SaleItem
from app.models.stock_movement import StockMovement
from app.models.automation_rule import AutomationRule
from app.models.automation_log import AutomationLog
from app.models.ai_prediction import AIPrediction

__all__ = [
    # Enums
    "UserRole",
    "PaymentMethod",
    "SaleStatus",
    "MovementType",
    "TriggerType",
    "ConditionOperator",
    "ActionType",
    "LogStatus",
    # Models
    "User",
    "Category",
    "Supplier",
    # New models
    "Product",
    "Sale",
    "SaleItem",
    "StockMovement",
    "AutomationRule",
    "AutomationLog",
    "AIPrediction",
]