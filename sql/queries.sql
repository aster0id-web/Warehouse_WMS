-- =============================================================================
-- Enterprise Warehouse & Logistics Management System (WMS)
-- R4: 10 Comprehensive DQL Reporting Queries (SQLite Compatible)
-- =============================================================================

-- Q1 [INNER JOIN]: Fulfilled & Active Sales Orders with Customer & Product Breakdown
SELECT
    so.order_number,
    c.name AS customer_name,
    so.status,
    ROUND(so.total_amount, 2) AS total_amount,
    GROUP_CONCAT(DISTINCT p.name) AS products,
    SUM(sol.quantity) AS total_units
FROM sales_orders so
INNER JOIN customers c ON so.customer_id = c.id
INNER JOIN sales_order_lines sol ON so.id = sol.sales_order_id
INNER JOIN products p ON sol.product_id = p.id
WHERE so.status IN ('shipped', 'delivered', 'confirmed')
GROUP BY so.id, so.order_number, c.name, so.status, so.total_amount
ORDER BY so.total_amount DESC;

-- Q2 [LEFT JOIN]: Complete Product Catalog with On-Hand Lot/Batch Stock (including 0-stock)
SELECT
    p.sku,
    p.name AS product_name,
    pc.name AS category_name,
    b.name AS brand_name,
    COALESCE(SUM(lb.quantity), 0) AS on_hand_qty,
    p.reorder_point
FROM products p
INNER JOIN product_categories pc ON p.category_id = pc.id
LEFT JOIN brands b ON p.brand_id = b.id
LEFT JOIN lots_batches lb ON p.id = lb.product_id AND lb.is_active = 1
GROUP BY p.id, p.sku, p.name, pc.name, b.name, p.reorder_point
ORDER BY on_hand_qty ASC;

-- Q3 [GROUP BY + HAVING]: Top B2B Customers with Total Order Value > 5,000
SELECT
    c.code AS customer_code,
    c.name AS customer_name,
    COUNT(so.id) AS order_count,
    ROUND(SUM(so.total_amount), 2) AS total_spend,
    ROUND(AVG(so.total_amount), 2) AS avg_order_value
FROM customers c
INNER JOIN sales_orders so ON c.id = so.customer_id
GROUP BY c.id, c.code, c.name
HAVING SUM(so.total_amount) > 5000
ORDER BY total_spend DESC;

-- Q4 [COUNT / SUM / AVG / MIN / MAX]: Stock Movement Valuation & Unit Metrics by Type
SELECT
    sm.movement_type,
    COUNT(sml.id) AS line_count,
    SUM(sml.quantity) AS total_units_moved,
    ROUND(AVG(sml.unit_cost), 2) AS avg_unit_cost,
    ROUND(MIN(sml.unit_cost), 2) AS min_unit_cost,
    ROUND(MAX(sml.unit_cost), 2) AS max_unit_cost,
    ROUND(SUM(sml.total_value), 2) AS total_movement_value
FROM stock_movements sm
INNER JOIN stock_movement_lines sml ON sm.id = sml.movement_id
GROUP BY sm.movement_type
ORDER BY total_movement_value DESC;

-- Q5 [EXISTS]: Suppliers with Active Purchase Orders
SELECT
    sup.code AS supplier_code,
    sup.name AS supplier_name,
    sup.contact_person,
    sup.payment_terms
FROM suppliers sup
WHERE EXISTS (
    SELECT 1
    FROM purchase_orders po
    WHERE po.supplier_id = sup.id
      AND po.status IN ('submitted', 'approved', 'partially_received', 'received')
)
ORDER BY sup.name;

-- Q6 [IN]: Products in Priority Industrial & Electronics Categories with Branch Stock
SELECT
    p.sku,
    p.name AS product_name,
    pc.name AS category_name,
    p.weight_per_unit,
    p.reorder_point
FROM products p
INNER JOIN product_categories pc ON p.category_id = pc.id
WHERE pc.name IN ('Electronics', 'Industrial Motors', 'Cold Chain')
ORDER BY pc.name, p.sku;

-- Q7 [BETWEEN]: Invoices Issued Within Active Billing Window & Value Band
SELECT
    inv.invoice_id,
    inv.invoice_type,
    inv.status,
    inv.issue_date,
    inv.due_date,
    ROUND(inv.total_amount, 2) AS total_amount
FROM invoices inv
WHERE inv.total_amount BETWEEN 1000 AND 50000
ORDER BY inv.issue_date DESC;

-- Q8 [LIKE]: Storage Locations Matching Receiving/Bulk Zone Code Patterns
SELECT
    sl.code AS location_code,
    wz.name AS zone_name,
    b.name AS branch_name,
    sh.capacity_units
FROM storage_locations sl
INNER JOIN warehouse_zones wz ON sl.zone_id = wz.id
INNER JOIN branches b ON wz.branch_id = b.id
INNER JOIN shelves sh ON sl.shelf_id = sh.id
WHERE sl.code LIKE '%-Z%'
  AND wz.name LIKE '%Zone%'
ORDER BY sl.code;

-- Q9 [UNION]: Unified Inbound (PO) & Outbound (SO) Order Activity Ledger
SELECT
    'INBOUND_PO' AS direction,
    po.po_number AS doc_number,
    sup.name AS counterparty,
    po.status,
    po.order_date,
    ROUND(po.total_amount, 2) AS total_amount
FROM purchase_orders po
INNER JOIN suppliers sup ON po.supplier_id = sup.id
UNION
SELECT
    'OUTBOUND_SO' AS direction,
    so.order_number AS doc_number,
    c.name AS counterparty,
    so.status,
    so.order_date,
    ROUND(so.total_amount, 2) AS total_amount
FROM sales_orders so
INNER JOIN customers c ON so.customer_id = c.id
ORDER BY order_date DESC, doc_number;

-- Q10 [CORRELATED SUBQUERY]: Storage Locations with Cycle Count Activity & Record Count
SELECT
    sl.code AS location_code,
    wz.name AS zone_name,
    (
        SELECT COUNT(*)
        FROM inventory_count_lines icl
        WHERE icl.storage_location_id = sl.id
    ) AS cycle_count_records,
    (
        SELECT COALESCE(SUM(sml.quantity), 0)
        FROM stock_movement_lines sml
        WHERE sml.storage_location_id = sl.id
    ) AS total_units_handled
FROM storage_locations sl
INNER JOIN warehouse_zones wz ON sl.zone_id = wz.id
WHERE (
    SELECT COUNT(*)
    FROM stock_movement_lines sml2
    WHERE sml2.storage_location_id = sl.id
) >= 0
ORDER BY total_units_handled DESC, sl.code;

-- Q11 [SET DIFFERENCE / EXCEPT]: Catalog Products Never Included in Any Sales Order
SELECT
    p.id AS product_id,
    p.sku,
    p.name AS product_name
FROM products p
EXCEPT
SELECT
    p.id AS product_id,
    p.sku,
    p.name AS product_name
FROM products p
INNER JOIN sales_order_lines sol ON p.id = sol.product_id
ORDER BY sku;

-- Q12 [RELATIONAL DIVISION / Double NOT EXISTS]: Branches Containing All Zone Types
SELECT
    b.code AS branch_code,
    b.name AS branch_name
FROM branches b
WHERE NOT EXISTS (
    SELECT DISTINCT wz_all.name
    FROM warehouse_zones wz_all
    WHERE NOT EXISTS (
        SELECT 1
        FROM warehouse_zones wz_b
        WHERE wz_b.branch_id = b.id
          AND wz_b.name = wz_all.name
    )
)
ORDER BY b.code;

