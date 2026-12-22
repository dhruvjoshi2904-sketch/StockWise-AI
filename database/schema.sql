-- STOCKWISE AI
-- Smart Inventory and Expiry Management System

-- 1. Categories
CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    category_name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT
);

-- 2. Suppliers
CREATE TABLE suppliers (
    supplier_id SERIAL PRIMARY KEY,
    supplier_name VARCHAR(150) NOT NULL,
    email VARCHAR(150),
    phone VARCHAR(30),
    address TEXT
);

-- 3. Products
CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    category_id INT NOT NULL REFERENCES categories(category_id),
    product_name VARCHAR(150) NOT NULL,
    sku VARCHAR(50) UNIQUE NOT NULL,
    selling_price NUMERIC(10,2) NOT NULL CHECK (selling_price >= 0),
    minimum_stock INT NOT NULL DEFAULT 5 CHECK (minimum_stock >= 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. Supplier and Product relationship
CREATE TABLE supplier_products (
    supplier_id INT REFERENCES suppliers(supplier_id),
    product_id INT REFERENCES products(product_id),
    purchase_price NUMERIC(10,2) NOT NULL CHECK (purchase_price >= 0),
    PRIMARY KEY (supplier_id, product_id)
);

-- 5. Inventory batches
CREATE TABLE inventory_batches (
    batch_id SERIAL PRIMARY KEY,
    product_id INT NOT NULL,
    supplier_id INT NOT NULL,
    batch_code VARCHAR(100) NOT NULL,
    expiry_date DATE,
    quantity_on_hand INT NOT NULL DEFAULT 0 CHECK (quantity_on_hand >= 0),
    unit_cost NUMERIC(10,2) NOT NULL CHECK (unit_cost >= 0),
    received_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (supplier_id, product_id)
        REFERENCES supplier_products(supplier_id, product_id),

    UNIQUE (supplier_id, product_id, batch_code)
);

-- 6. Stock movements
CREATE TABLE stock_movements (
    movement_id SERIAL PRIMARY KEY,
    batch_id INT NOT NULL REFERENCES inventory_batches(batch_id),
    movement_type VARCHAR(20) NOT NULL
        CHECK (movement_type IN ('RECEIVE', 'SELL', 'WASTE')),
    quantity INT NOT NULL CHECK (quantity > 0),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for faster searches
CREATE INDEX idx_products_category
ON products(category_id);

CREATE INDEX idx_batches_expiry
ON inventory_batches(expiry_date);

CREATE INDEX idx_movements_batch
ON stock_movements(batch_id);

-- Low stock report
CREATE VIEW low_stock_report AS
SELECT
    p.product_id,
    p.product_name,
    p.minimum_stock,
    COALESCE(SUM(b.quantity_on_hand), 0) AS current_stock
FROM products p
LEFT JOIN inventory_batches b
    ON p.product_id = b.product_id
GROUP BY p.product_id, p.product_name, p.minimum_stock
HAVING COALESCE(SUM(b.quantity_on_hand), 0) <= p.minimum_stock;

-- Expiry report: products expiring within 30 days
CREATE VIEW expiry_alert_report AS
SELECT
    p.product_name,
    b.batch_code,
    b.expiry_date,
    b.quantity_on_hand
FROM inventory_batches b
JOIN products p
    ON b.product_id = p.product_id
WHERE b.expiry_date BETWEEN CURRENT_DATE AND CURRENT_DATE + 30
AND b.quantity_on_hand > 0;
-- Automatically update inventory when a stock movement is recorded

CREATE OR REPLACE FUNCTION update_inventory_after_movement()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.movement_type = 'RECEIVE' THEN

        UPDATE inventory_batches
        SET quantity_on_hand = quantity_on_hand + NEW.quantity
        WHERE batch_id = NEW.batch_id;

    ELSIF NEW.movement_type IN ('SELL', 'WASTE') THEN

        UPDATE inventory_batches
        SET quantity_on_hand = quantity_on_hand - NEW.quantity
        WHERE batch_id = NEW.batch_id
        AND quantity_on_hand >= NEW.quantity;

        IF NOT FOUND THEN
            RAISE EXCEPTION
                'Insufficient stock for batch ID %',
                NEW.batch_id;
        END IF;

    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_update_inventory
BEFORE INSERT ON stock_movements
FOR EACH ROW
EXECUTE FUNCTION update_inventory_after_movement();