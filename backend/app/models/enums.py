"""Python enum classes matching MySQL ENUM definitions exactly."""

from enum import Enum


class UserRole(str, Enum):
    """User roles matching the MySQL ENUM('admin', 'manager', 'staff')."""
    ADMIN = "admin"
    MANAGER = "manager"
    STAFF = "staff"


class PaymentMethod(str, Enum):
    """Payment methods matching the MySQL ENUM('cash', 'card', 'mobile_wallet', 'other')."""
    CASH = "cash"
    CARD = "card"
    MOBILE_WALLET = "mobile_wallet"
    OTHER = "other"


class SaleStatus(str, Enum):
    """Sale status matching the MySQL ENUM('completed', 'cancelled')."""
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class MovementType(str, Enum):
    """Stock movement types matching the MySQL ENUM."""
    OPENING_BALANCE = "opening_balance"
    PURCHASE_IN = "purchase_in"
    SALE_OUT = "sale_out"
    RETURN_IN = "return_in"
    ADJUSTMENT_IN = "adjustment_in"
    ADJUSTMENT_OUT = "adjustment_out"


class TriggerType(str, Enum):
    """Automation trigger types matching the MySQL ENUM('low_stock', 'stock_threshold')."""
    LOW_STOCK = "low_stock"
    STOCK_THRESHOLD = "stock_threshold"


class ConditionOperator(str, Enum):
    """Condition operators matching the MySQL ENUM('<', '<=', '=', '>=', '>')."""
    LT = "<"
    LE = "<="
    EQ = "="
    GE = ">="
    GT = ">"


class ActionType(str, Enum):
    """Automation action types matching the MySQL ENUM."""
    SEND_NOTIFICATION = "send_notification"
    CREATE_RESTOCK_SUGGESTION = "create_restock_suggestion"
    LOG_ONLY = "log_only"


class LogStatus(str, Enum):
    """Automation log status matching the MySQL ENUM('success', 'failed', 'skipped')."""
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"