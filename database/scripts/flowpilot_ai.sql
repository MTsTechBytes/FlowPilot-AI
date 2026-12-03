-- ============================================================
-- FlowPilot AI - Database Schema
-- MySQL 8.0.16+ | InnoDB | utf8mb4
-- Version: 1.0
--
-- IMPORTANT:
-- 1. Run this script in MySQL Workbench using a user allowed to
--    CREATE DATABASE and CREATE TABLE.
-- 2. This script creates the schema only. It does not insert demo data.
-- 3. All timestamps are intended to be stored in UTC. This script
--    sets the current session timezone to UTC.
-- 4. Stock changes must be performed by the backend in one
--    transaction together with the corresponding stock_movements row.
-- ============================================================

CREATE DATABASE IF NOT EXISTS flowpilot_ai
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE flowpilot_ai;

SET time_zone = '+00:00';

-- ------------------------------------------------------------
-- 1. users
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    user_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'manager', 'staff') NOT NULL DEFAULT 'staff',
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT pk_users PRIMARY KEY (user_id),
    CONSTRAINT uq_users_email UNIQUE (email),
    CONSTRAINT chk_users_is_active CHECK (is_active IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 2. categories
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS categories (
    category_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    description VARCHAR(255) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_categories PRIMARY KEY (category_id),
    CONSTRAINT uq_categories_name UNIQUE (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 3. suppliers
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    name VARCHAR(150) NOT NULL,
    contact_person VARCHAR(100) NULL,
    email VARCHAR(255) NULL,
    phone VARCHAR(30) NULL,
    address VARCHAR(255) NULL,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_suppliers PRIMARY KEY (supplier_id),
    CONSTRAINT uq_suppliers_name UNIQUE (name),
    CONSTRAINT chk_suppliers_is_active CHECK (is_active IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 4. products
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS products (
    product_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    sku VARCHAR(50) NOT NULL,
    name VARCHAR(150) NOT NULL,
    description TEXT NULL,
    category_id INT UNSIGNED NOT NULL,
    supplier_id INT UNSIGNED NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    cost_price DECIMAL(10,2) NOT NULL DEFAULT 0.00,

    -- Signed INT is intentional; CHECK prevents negative stock.
    current_stock INT NOT NULL DEFAULT 0,

    reorder_level INT UNSIGNED NOT NULL DEFAULT 10,
    lead_time_days SMALLINT UNSIGNED NOT NULL DEFAULT 7,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT pk_products PRIMARY KEY (product_id),
    CONSTRAINT uq_products_sku UNIQUE (sku),

    CONSTRAINT chk_products_unit_price CHECK (unit_price >= 0),
    CONSTRAINT chk_products_cost_price CHECK (cost_price >= 0),
    CONSTRAINT chk_products_current_stock CHECK (current_stock >= 0),
    CONSTRAINT chk_products_is_active CHECK (is_active IN (0, 1)),

    CONSTRAINT fk_products_category
        FOREIGN KEY (category_id)
        REFERENCES categories (category_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,

    CONSTRAINT fk_products_supplier
        FOREIGN KEY (supplier_id)
        REFERENCES suppliers (supplier_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,

    INDEX idx_products_category (category_id),
    INDEX idx_products_supplier (supplier_id),
    INDEX idx_products_stock_reorder (current_stock, reorder_level)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 5. sales
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sales (
    sale_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id INT UNSIGNED NOT NULL,
    customer_name VARCHAR(100) NULL,
    sale_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    payment_method ENUM('cash', 'card', 'mobile_wallet', 'other')
        NOT NULL DEFAULT 'cash',
    status ENUM('completed', 'cancelled') NOT NULL DEFAULT 'completed',
    notes VARCHAR(255) NULL,

    CONSTRAINT pk_sales PRIMARY KEY (sale_id),
    CONSTRAINT chk_sales_total_amount CHECK (total_amount >= 0),

    CONSTRAINT fk_sales_user
        FOREIGN KEY (user_id)
        REFERENCES users (user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,

    INDEX idx_sales_user (user_id),
    INDEX idx_sales_sale_date (sale_date),
    INDEX idx_sales_status_date (status, sale_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 6. sale_items
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sale_items (
    sale_item_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    sale_id INT UNSIGNED NOT NULL,
    product_id INT UNSIGNED NOT NULL,
    quantity INT UNSIGNED NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,

    CONSTRAINT pk_sale_items PRIMARY KEY (sale_item_id),
    CONSTRAINT uq_sale_items_sale_product UNIQUE (sale_id, product_id),
    CONSTRAINT chk_sale_items_quantity CHECK (quantity > 0),
    CONSTRAINT chk_sale_items_unit_price CHECK (unit_price >= 0),

    CONSTRAINT fk_sale_items_sale
        FOREIGN KEY (sale_id)
        REFERENCES sales (sale_id)
        ON DELETE CASCADE ON UPDATE CASCADE,

    CONSTRAINT fk_sale_items_product
        FOREIGN KEY (product_id)
        REFERENCES products (product_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,

    INDEX idx_sale_items_product (product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 7. stock_movements
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS stock_movements (
    movement_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    product_id INT UNSIGNED NOT NULL,
    user_id INT UNSIGNED NULL,
    sale_id INT UNSIGNED NULL,

    movement_type ENUM(
        'opening_balance',
        'purchase_in',
        'sale_out',
        'return_in',
        'adjustment_in',
        'adjustment_out'
    ) NOT NULL,

    quantity_change INT NOT NULL,

    -- Signed INT is intentional to make signed arithmetic predictable.
    -- The CHECK constraints below prohibit negative stock snapshots.
    stock_before INT NOT NULL,
    stock_after INT NOT NULL,

    notes VARCHAR(255) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_stock_movements PRIMARY KEY (movement_id),

    CONSTRAINT chk_sm_direction CHECK (
        (
            movement_type IN (
                'opening_balance',
                'purchase_in',
                'return_in',
                'adjustment_in'
            )
            AND quantity_change > 0
        )
        OR
        (
            movement_type IN ('sale_out', 'adjustment_out')
            AND quantity_change < 0
        )
    ),

    CONSTRAINT chk_sm_balance CHECK (
        stock_after = stock_before + quantity_change
    ),

    CONSTRAINT chk_sm_before_nonneg CHECK (stock_before >= 0),
    CONSTRAINT chk_sm_after_nonneg CHECK (stock_after >= 0),

    CONSTRAINT fk_sm_product
        FOREIGN KEY (product_id)
        REFERENCES products (product_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,

    CONSTRAINT fk_sm_user
        FOREIGN KEY (user_id)
        REFERENCES users (user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,

    CONSTRAINT fk_sm_sale
        FOREIGN KEY (sale_id)
        REFERENCES sales (sale_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,

    INDEX idx_sm_user (user_id),
    INDEX idx_sm_sale (sale_id),
    INDEX idx_sm_product_created (product_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 8. automation_rules
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS automation_rules (
    rule_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id INT UNSIGNED NOT NULL,
    product_id INT UNSIGNED NULL,
    rule_name VARCHAR(120) NOT NULL,
    trigger_type ENUM('low_stock', 'stock_threshold')
        NOT NULL DEFAULT 'low_stock',
    condition_operator ENUM('<', '<=', '=', '>=', '>')
        NOT NULL DEFAULT '<=',
    threshold_value INT UNSIGNED NULL,
    action_type ENUM(
        'send_notification',
        'create_restock_suggestion',
        'log_only'
    ) NOT NULL DEFAULT 'send_notification',
    is_enabled TINYINT(1) NOT NULL DEFAULT 1,
    last_executed_at DATETIME NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT pk_automation_rules PRIMARY KEY (rule_id),
    CONSTRAINT chk_ar_is_enabled CHECK (is_enabled IN (0, 1)),
    CONSTRAINT chk_ar_threshold_required CHECK (
        (trigger_type = 'stock_threshold' AND threshold_value IS NOT NULL)
        OR
        (trigger_type = 'low_stock' AND threshold_value IS NULL)
    ),

    CONSTRAINT fk_ar_user
        FOREIGN KEY (user_id)
        REFERENCES users (user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,

    CONSTRAINT fk_ar_product
        FOREIGN KEY (product_id)
        REFERENCES products (product_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,

    INDEX idx_ar_user (user_id),
    INDEX idx_ar_product_enabled (product_id, is_enabled),
    INDEX idx_ar_enabled_trigger (is_enabled, trigger_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 9. automation_logs
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS automation_logs (
    log_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    rule_id INT UNSIGNED NOT NULL,
    product_id INT UNSIGNED NULL,
    executed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status ENUM('success', 'failed', 'skipped') NOT NULL,
    stock_level_at_trigger INT UNSIGNED NULL,
    message VARCHAR(500) NULL,

    CONSTRAINT pk_automation_logs PRIMARY KEY (log_id),

    CONSTRAINT fk_al_rule
        FOREIGN KEY (rule_id)
        REFERENCES automation_rules (rule_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,

    CONSTRAINT fk_al_product
        FOREIGN KEY (product_id)
        REFERENCES products (product_id)
        ON DELETE SET NULL ON UPDATE CASCADE,

    INDEX idx_al_rule_executed (rule_id, executed_at),
    INDEX idx_al_product_executed (product_id, executed_at),
    INDEX idx_al_status_executed (status, executed_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 10. ai_predictions
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai_predictions (
    prediction_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    product_id INT UNSIGNED NOT NULL,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    predicted_demand DECIMAL(10,2) NOT NULL,
    stockout_risk DECIMAL(5,4) NOT NULL DEFAULT 0.0000,
    recommended_restock_qty INT UNSIGNED NOT NULL DEFAULT 0,
    stock_at_prediction INT UNSIGNED NOT NULL,
    model_name VARCHAR(60) NULL,
    generated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_ai_predictions PRIMARY KEY (prediction_id),
    CONSTRAINT chk_ai_period CHECK (period_end >= period_start),
    CONSTRAINT chk_ai_demand CHECK (predicted_demand >= 0),
    CONSTRAINT chk_ai_stockout_risk CHECK (stockout_risk BETWEEN 0 AND 1),

    CONSTRAINT fk_ai_product
        FOREIGN KEY (product_id)
        REFERENCES products (product_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,

    INDEX idx_ai_product_generated (product_id, generated_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- VERIFICATION QUERIES
-- Run after the CREATE TABLE statements complete successfully.
-- ============================================================

-- 1. Confirm the selected database and MySQL version.
SELECT DATABASE() AS selected_database, VERSION() AS mysql_version;

-- 2. List all ten tables.
SHOW FULL TABLES FROM flowpilot_ai;

-- 3. Inspect each table structure.
DESCRIBE users;
DESCRIBE categories;
DESCRIBE suppliers;
DESCRIBE products;
DESCRIBE sales;
DESCRIBE sale_items;
DESCRIBE stock_movements;
DESCRIBE automation_rules;
DESCRIBE automation_logs;
DESCRIBE ai_predictions;

-- 4. Inspect foreign keys.
SELECT
    TABLE_NAME,
    COLUMN_NAME,
    CONSTRAINT_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'flowpilot_ai'
  AND REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY TABLE_NAME, CONSTRAINT_NAME;

-- 5. Inspect CHECK constraints.
SELECT
    tc.TABLE_NAME,
    tc.CONSTRAINT_NAME,
    cc.CHECK_CLAUSE
FROM information_schema.TABLE_CONSTRAINTS AS tc
JOIN information_schema.CHECK_CONSTRAINTS AS cc
  ON cc.CONSTRAINT_SCHEMA = tc.CONSTRAINT_SCHEMA
 AND cc.CONSTRAINT_NAME = tc.CONSTRAINT_NAME
WHERE tc.CONSTRAINT_SCHEMA = 'flowpilot_ai'
  AND tc.CONSTRAINT_TYPE = 'CHECK'
ORDER BY tc.TABLE_NAME, tc.CONSTRAINT_NAME;

-- 6. Inspect indexes.
SELECT
    TABLE_NAME,
    INDEX_NAME,
    NON_UNIQUE,
    COLUMN_NAME,
    SEQ_IN_INDEX
FROM information_schema.STATISTICS
WHERE TABLE_SCHEMA = 'flowpilot_ai'
ORDER BY TABLE_NAME, INDEX_NAME, SEQ_IN_INDEX;

-- ============================================================
-- IMPORTANT APPLICATION-LEVEL RULES (not fully enforceable by
-- these declarative constraints alone):
--
-- A. New products start with current_stock = 0. If opening stock
--    is supplied, insert an opening_balance movement from 0 to N
--    and set current_stock = N in the SAME transaction.
--
-- B. Never accept current_stock directly from the Android client.
--    Only the backend stock service may change it.
--
-- C. Every stock change and its stock_movements row must be
--    committed or rolled back together.
--
-- D. For sales: lock products using SELECT ... FOR UPDATE in
--    ascending product_id order; validate stock; insert sale and
--    sale_items; update stock; insert sale_out movements; calculate
--    total_amount; then commit.
--
-- E. Sale cancellation: lock the sale, require status='completed',
--    create return_in movements and restore stock in one transaction,
--    then set status='cancelled'. This prevents double returns.
--
-- F. stock_movements is append-only. Do not expose UPDATE or DELETE
--    endpoints for it.
--
-- G. Opening balance is allowed only once per product, before any
--    other movement. Enforce this in the backend transaction.
--
-- H. Sale_out and return_in movements linked to a sale must include
--    sale_id. Manual movements must use sale_id = NULL.
--
-- I. sale_items.unit_price is copied from products.unit_price by
--    the backend inside the locked sale transaction.
--
-- J. automation_rules are disabled, not deleted, so their logs
--    remain available. automation_logs.rule_id uses RESTRICT.
--
-- K. All users share the same business catalog. Roles control
--    permissions, not row-level data ownership.
-- ============================================================
