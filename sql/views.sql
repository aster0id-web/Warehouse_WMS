-- =============================================================================
-- Enterprise Warehouse & Logistics Management System (WMS)
-- SQL Views & Synonyms (SQLite Executable + Oracle/SQL Server Synonym Reference)
-- =============================================================================

-- 1. Inventory Summary View (repaired subquery with product_id + GROUP BY)
DROP VIEW IF EXISTS inventory_summary;
CREATE VIEW inventory_summary AS
SELECT
    sl.code AS location_code,
    p.id AS product_id,
    p.sku AS product_sku,
    p.name AS product_name,
    SUM(bl.current_stock) AS current_stock
FROM storage_locations sl
JOIN (
    SELECT
        storage_location_id,
        product_id,
        SUM(quantity) AS current_stock
    FROM stock_movement_lines
    GROUP BY storage_location_id, product_id
) bl ON sl.id = bl.storage_location_id
JOIN products p ON p.id = bl.product_id
GROUP BY sl.code, p.id, p.sku, p.name;

-- 2. Shipment Status View (repaired customer JOIN instead of invalid dot-notation)
DROP VIEW IF EXISTS shipment_status;
CREATE VIEW shipment_status AS
SELECT
    s.shipment_id,
    c.name AS customer_name,
    s.status,
    GROUP_CONCAT(DISTINCT p.name) AS products,
    MAX(t.departure_time) AS departure_time
FROM shipments s
JOIN customers c ON s.customer_id = c.id
JOIN shipment_lines sl ON s.id = sl.shipment_id
JOIN products p ON sl.product_id = p.id
LEFT JOIN trips t ON s.route_id = t.route_id
GROUP BY s.id, s.shipment_id, c.name, s.status;

-- 3. Low Stock Alerts View
DROP VIEW IF EXISTS v_low_stock_alerts;
CREATE VIEW v_low_stock_alerts AS
SELECT
    p.id AS product_id,
    p.sku,
    p.name AS product_name,
    pc.name AS category_name,
    p.reorder_point,
    p.max_stock_level,
    COALESCE(SUM(lb.quantity), 0) AS on_hand_qty,
    CASE
        WHEN COALESCE(SUM(lb.quantity), 0) <= p.reorder_point THEN 'REORDER_NOW'
        WHEN COALESCE(SUM(lb.quantity), 0) <= p.reorder_point * 2 THEN 'WATCH'
        ELSE 'HEALTHY'
    END AS stock_health
FROM products p
JOIN product_categories pc ON p.category_id = pc.id
LEFT JOIN lots_batches lb ON p.id = lb.product_id AND lb.is_active = 1
GROUP BY p.id, p.sku, p.name, pc.name, p.reorder_point, p.max_stock_level;

-- 4. Warehouse Bin Utilization View
DROP VIEW IF EXISTS v_warehouse_bin_utilization;
CREATE VIEW v_warehouse_bin_utilization AS
SELECT
    b.code AS branch_code,
    wz.code AS zone_code,
    wz.name AS zone_name,
    sl.code AS location_code,
    sh.capacity_units AS bin_capacity,
    COALESCE(SUM(sml.quantity), 0) AS moved_units,
    ROUND(COALESCE(SUM(sml.quantity), 0) * 100.0 / NULLIF(sh.capacity_units, 0), 2) AS utilization_pct
FROM storage_locations sl
JOIN warehouse_zones wz ON sl.zone_id = wz.id
JOIN branches b ON wz.branch_id = b.id
JOIN shelves sh ON sl.shelf_id = sh.id
LEFT JOIN stock_movement_lines sml ON sl.id = sml.storage_location_id
GROUP BY b.code, wz.code, wz.name, sl.code, sh.capacity_units;

-- 5. Supplier Fulfillment Scorecard View
DROP VIEW IF EXISTS v_supplier_fulfillment_scorecard;
CREATE VIEW v_supplier_fulfillment_scorecard AS
SELECT
    sup.code AS supplier_code,
    sup.name AS supplier_name,
    COUNT(DISTINCT po.id) AS total_orders,
    COALESCE(SUM(pol.quantity_ordered), 0) AS total_qty_ordered,
    COALESCE(SUM(pol.quantity_received), 0) AS total_qty_received,
    COALESCE(ROUND(COALESCE(SUM(pol.quantity_received), 0) * 100.0 / NULLIF(SUM(pol.quantity_ordered), 0), 2), 0.0) AS fulfillment_rate_pct,
    ROUND(COALESCE(SUM(pol.total_price), 0), 2) AS total_spend
FROM suppliers sup
LEFT JOIN purchase_orders po ON sup.id = po.supplier_id
LEFT JOIN purchase_order_lines pol ON po.id = pol.purchase_order_id
GROUP BY sup.id, sup.code, sup.name;

-- 6. Fleet Maintenance Status View
DROP VIEW IF EXISTS v_fleet_maintenance_status;
CREATE VIEW v_fleet_maintenance_status AS
SELECT
    v.license_plate,
    vt.name AS vehicle_type,
    v.brand || ' ' || v.model AS vehicle_model,
    COUNT(mj.id) AS total_jobs,
    SUM(CASE WHEN mj.is_completed = 0 THEN 1 ELSE 0 END) AS open_jobs,
    ROUND(COALESCE(SUM(mj.cost), 0), 2) AS total_maintenance_cost,
    MAX(mj.mileage_at_service) AS last_service_mileage
FROM vehicles v
JOIN vehicle_types vt ON v.vehicle_type_id = vt.id
LEFT JOIN maintenance_jobs mj ON v.id = mj.vehicle_id
GROUP BY v.id, v.license_plate, vt.name, v.brand, v.model;

-- =============================================================================
-- Synonyms (Oracle / SQL Server Compatibility Reference; SQLite uses Views)
-- =============================================================================
-- CREATE SYNONYM syn_inv_summary FOR inventory_summary;
-- CREATE SYNONYM syn_ship_status FOR shipment_status;
-- CREATE SYNONYM syn_low_stock   FOR v_low_stock_alerts;
-- CREATE SYNONYM syn_bin_util    FOR v_warehouse_bin_utilization;
-- CREATE SYNONYM syn_sup_score   FOR v_supplier_fulfillment_scorecard;
-- CREATE SYNONYM syn_fleet_maint FOR v_fleet_maintenance_status;
