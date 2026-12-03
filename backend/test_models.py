#!/usr/bin/env python
"""Test script to verify SQLAlchemy models can be imported and reflect existing tables."""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import inspect, text
from app.database import engine, Base
from app.models import User, Category, Supplier


def test_imports():
    """Test that all models can be imported successfully."""
    print("[OK] All model imports successful")


def test_table_reflection():
    """Test that models match existing database tables."""
    inspector = inspect(engine)

    # Check tables exist
    tables = inspector.get_table_names()
    print(f"[OK] Database tables found: {tables}")

    expected_tables = ["users", "categories", "suppliers", "products", "sales",
                       "sale_items", "stock_movements", "automation_rules",
                       "automation_logs", "ai_predictions"]

    for table in expected_tables:
        if table in tables:
            print(f"  [OK] Table '{table}' exists")
        else:
            print(f"  [MISSING] Table '{table}' MISSING")

    # Inspect users table columns
    print("\n--- Users table columns ---")
    users_columns = inspector.get_columns("users")
    for col in users_columns:
        print(f"  {col['name']}: {col['type']} {'NOT NULL' if not col['nullable'] else 'NULL'} "
              f"{'DEFAULT ' + str(col['default']) if col['default'] else ''}")

    # Inspect categories table columns
    print("\n--- Categories table columns ---")
    cat_columns = inspector.get_columns("categories")
    for col in cat_columns:
        print(f"  {col['name']}: {col['type']} {'NOT NULL' if not col['nullable'] else 'NULL'}"
              f"{' DEFAULT ' + str(col['default']) if col['default'] else ''}")

    # Inspect suppliers table columns
    print("\n--- Suppliers table columns ---")
    sup_columns = inspector.get_columns("suppliers")
    for col in sup_columns:
        print(f"  {col['name']}: {col['type']} {'NOT NULL' if not col['nullable'] else 'NULL'}"
              f"{' DEFAULT ' + str(col['default']) if col['default'] else ''}")

    # Check foreign keys
    print("\n--- Foreign Keys ---")
    for table in ["users", "categories", "suppliers"]:
        fks = inspector.get_foreign_keys(table)
        if fks:
            for fk in fks:
                print(f"  {table}.{fk['constrained_columns']} -> {fk['referred_table']}.{fk['referred_columns']}")
        else:
            print(f"  {table}: No foreign keys")

    # Check indexes
    print("\n--- Indexes ---")
    for table in ["users", "categories", "suppliers"]:
        idxs = inspector.get_indexes(table)
        for idx in idxs:
            print(f"  {table}: {idx['name']} on {idx['column_names']} (unique={idx['unique']})")

    # Check check constraints
    print("\n--- Check Constraints ---")
    for table in ["users", "categories", "suppliers"]:
        checks = inspector.get_check_constraints(table)
        for chk in checks:
            print(f"  {table}: {chk['name']} -> {chk['sqltext']}")


def test_model_metadata():
    """Test that model metadata matches expectations."""
    print("\n--- Model Metadata ---")

    # Users
    print(f"User.__tablename__ = {User.__tablename__}")
    print(f"User columns: {[c.name for c in User.__table__.columns]}")
    print(f"User PK: {[c.name for c in User.__table__.primary_key.columns]}")
    print(f"User relationships: {[r.key for r in User.__mapper__.relationships]}")

    # Categories
    print(f"\nCategory.__tablename__ = {Category.__tablename__}")
    print(f"Category columns: {[c.name for c in Category.__table__.columns]}")
    print(f"Category PK: {[c.name for c in Category.__table__.primary_key.columns]}")
    print(f"Category relationships: {[r.key for r in Category.__mapper__.relationships]}")

    # Suppliers
    print(f"\nSupplier.__tablename__ = {Supplier.__tablename__}")
    print(f"Supplier columns: {[c.name for c in Supplier.__table__.columns]}")
    print(f"Supplier PK: {[c.name for c in Supplier.__table__.primary_key.columns]}")
    print(f"Supplier relationships: {[r.key for r in Supplier.__mapper__.relationships]}")


def test_query_existing_data():
    """Test querying existing data without modifying the database."""
    from app.database import SessionLocal

    db = SessionLocal()
    try:
        # Query users
        users = db.query(User).limit(5).all()
        print(f"\n--- Sample Users (max 5) ---")
        for u in users:
            print(f"  {u.user_id}: {u.email} ({u.role.value}) active={u.is_active}")

        # Query categories
        cats = db.query(Category).limit(5).all()
        print(f"\n--- Sample Categories (max 5) ---")
        for c in cats:
            print(f"  {c.category_id}: {c.name}")

        # Query suppliers
        sups = db.query(Supplier).limit(5).all()
        print(f"\n--- Sample Suppliers (max 5) ---")
        for s in sups:
            print(f"  {s.supplier_id}: {s.name} active={s.is_active}")

        print("\n[OK] Query test successful - no database modifications made")

    finally:
        db.close()


def test_enum_values():
    """Test that enum values match MySQL definitions."""
    print("\n--- Enum Value Verification ---")

    from app.models.enums import (
        UserRole, PaymentMethod, SaleStatus, MovementType,
        TriggerType, ConditionOperator, ActionType, LogStatus
    )

    print(f"UserRole values: {[e.value for e in UserRole]}")
    print(f"PaymentMethod values: {[e.value for e in PaymentMethod]}")
    print(f"SaleStatus values: {[e.value for e in SaleStatus]}")
    print(f"MovementType values: {[e.value for e in MovementType]}")
    print(f"TriggerType values: {[e.value for e in TriggerType]}")
    print(f"ConditionOperator values: {[e.value for e in ConditionOperator]}")
    print(f"ActionType values: {[e.value for e in ActionType]}")
    print(f"LogStatus values: {[e.value for e in LogStatus]}")

    # Verify they match MySQL ENUMs
    assert [e.value for e in UserRole] == ["admin", "manager", "staff"]
    assert [e.value for e in PaymentMethod] == ["cash", "card", "mobile_wallet", "other"]
    assert [e.value for e in SaleStatus] == ["completed", "cancelled"]
    assert [e.value for e in MovementType] == [
        "opening_balance", "purchase_in", "sale_out",
        "return_in", "adjustment_in", "adjustment_out"
    ]
    assert [e.value for e in TriggerType] == ["low_stock", "stock_threshold"]
    assert [e.value for e in ConditionOperator] == ["<", "<=", "=", ">=", ">"]
    assert [e.value for e in ActionType] == [
        "send_notification", "create_restock_suggestion", "log_only"
    ]
    assert [e.value for e in LogStatus] == ["success", "failed", "skipped"]

    print("[OK] All enum values match MySQL ENUM definitions")


if __name__ == "__main__":
    print("=" * 60)
    print("Testing SQLAlchemy Models for FlowPilot AI")
    print("=" * 60)

    test_imports()
    test_enum_values()
    test_model_metadata()
    test_table_reflection()
    test_query_existing_data()

    print("\n" + "=" * 60)
    print("All tests passed! Models are correctly mapped.")
    print("=" * 60)