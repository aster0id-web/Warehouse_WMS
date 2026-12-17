-- =============================================================================
-- Enterprise Warehouse & Logistics Management System (WMS)
-- DCL (Data Control Language): Least-Privilege Roles, Users, GRANT & REVOKE
-- Note: Standard SQL DCL (PostgreSQL / Oracle / MySQL 8+ compatible).
--       In Django + SQLite, enforced via Django Groups & Permissions (see seed_db.py).
-- =============================================================================

-- 1. Create Least-Privilege Database Roles
CREATE ROLE wms_admin;
CREATE ROLE warehouse_manager;
CREATE ROLE inventory_clerk;
CREATE ROLE report_viewer;

-- 2. Create Demo Database Users
CREATE USER 'admin'   IDENTIFIED BY 'admin123';
CREATE USER 'manager' IDENTIFIED BY 'manager123';
CREATE USER 'clerk'   IDENTIFIED BY 'clerk123';
CREATE USER 'viewer'  IDENTIFIED BY 'viewer123';

-- 3. Assign Privileges to Roles (GRANT)

-- wms_admin: Full DDL/DML/DQL control across all WMS tables & views
GRANT ALL PRIVILEGES ON products TO wms_admin;
GRANT ALL PRIVILEGES ON storage_locations TO wms_admin;
GRANT ALL PRIVILEGES ON sales_orders TO wms_admin;
GRANT ALL PRIVILEGES ON purchase_orders TO wms_admin;
GRANT ALL PRIVILEGES ON shipments TO wms_admin;
GRANT ALL PRIVILEGES ON invoices TO wms_admin;
GRANT ALL PRIVILEGES ON system_logs TO wms_admin;

-- warehouse_manager: Operational read/write without destructive schema/log deletion
GRANT SELECT, INSERT, UPDATE ON products TO warehouse_manager;
GRANT SELECT, INSERT, UPDATE ON storage_locations TO warehouse_manager;
GRANT SELECT, INSERT, UPDATE ON sales_orders TO warehouse_manager;
GRANT SELECT, INSERT, UPDATE ON purchase_orders TO warehouse_manager;
GRANT SELECT, INSERT, UPDATE ON shipments TO warehouse_manager;
GRANT SELECT ON invoices TO warehouse_manager;
GRANT SELECT ON inventory_summary TO warehouse_manager;
GRANT SELECT ON shipment_status TO warehouse_manager;

-- inventory_clerk: Scoped to inventory counts, stock movements, and picking/packing
GRANT SELECT ON products TO inventory_clerk;
GRANT SELECT ON storage_locations TO inventory_clerk;
GRANT SELECT, INSERT, UPDATE ON stock_movements TO inventory_clerk;
GRANT SELECT, INSERT, UPDATE ON stock_movement_lines TO inventory_clerk;
GRANT SELECT, INSERT, UPDATE ON inventory_counts TO inventory_clerk;
GRANT SELECT, INSERT, UPDATE ON inventory_count_lines TO inventory_clerk;
GRANT SELECT, INSERT, UPDATE ON picking_tasks TO inventory_clerk;
GRANT SELECT, INSERT, UPDATE ON packing_tasks TO inventory_clerk;

-- report_viewer: Strictly read-only DQL access to reporting views and summaries
GRANT SELECT ON inventory_summary TO report_viewer;
GRANT SELECT ON shipment_status TO report_viewer;
GRANT SELECT ON v_low_stock_alerts TO report_viewer;
GRANT SELECT ON v_warehouse_bin_utilization TO report_viewer;
GRANT SELECT ON v_supplier_fulfillment_scorecard TO report_viewer;
GRANT SELECT ON v_fleet_maintenance_status TO report_viewer;

-- 4. Assign Roles to Users
GRANT wms_admin         TO 'admin';
GRANT warehouse_manager TO 'manager';
GRANT inventory_clerk   TO 'clerk';
GRANT report_viewer     TO 'viewer';

-- 5. Least-Privilege Revocations (REVOKE)
REVOKE DELETE ON invoices FROM warehouse_manager;
REVOKE DELETE ON system_logs FROM warehouse_manager;
REVOKE INSERT, UPDATE, DELETE ON purchase_orders FROM inventory_clerk;
REVOKE INSERT, UPDATE, DELETE ON sales_orders FROM report_viewer;
