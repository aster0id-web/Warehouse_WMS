-- =============================================================================
-- Enterprise Warehouse & Logistics Management System (WMS)
-- DML Showcase: INSERT, UPDATE, DELETE with Referential Integrity
-- Note: Full 76-table dataset generation is automated via `python seed_db.py`.
-- =============================================================================

-- 1. INSERT: Register a new Product Category and Product (Parent -> Child order)
INSERT INTO product_categories (name, code, description, is_active, created_at)
VALUES ('Automated Guided Vehicles', 'CAT99', 'Autonomous warehouse robotics', 1, CURRENT_TIMESTAMP);

INSERT INTO products (
    sku, name, description, category_id, unit_of_measure,
    weight_per_unit, dimensions_l_x_w_x_h, reorder_point, max_stock_level, is_active, created_at
)
SELECT
    'SKU-9901',
    'AGV Pallet Mover M1',
    'Autonomous mobile robot for pallet transport',
    id,
    'pcs',
    240.00,
    '120x80x60 cm',
    2,
    10,
    1,
    CURRENT_TIMESTAMP
FROM product_categories
WHERE code = 'CAT99';

-- 2. UPDATE: Adjust reorder point and max stock level safely using WHERE on unique SKU
UPDATE products
SET reorder_point = 3,
    max_stock_level = 15
WHERE sku = 'SKU-9901';

-- 3. DELETE: Remove child record first, then parent record (respecting FK integrity)
DELETE FROM products
WHERE sku = 'SKU-9901';

DELETE FROM product_categories
WHERE code = 'CAT99';
