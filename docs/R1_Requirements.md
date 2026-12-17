# R1: System Requirements & Three-Schema Architecture
**Course:** CNC 314 — Database Systems (E-JUST, Dr. Mohamed Issa)  
**Project:** Enterprise Warehouse & Logistics Management System (WMS)  
**Stack:** Django 6.1.4 + SQLite (`db.sqlite3`) — 76 Entities, 150 Relationships, 79 `CHECK` Constraints, 3 `UNIQUE` Constraints, 99 Indexes

---

## 1. System Scope & Objectives
The Enterprise Warehouse & Logistics Management System (WMS) unifies multi-branch warehousing, inventory control, inbound procurement, outbound order fulfillment, fleet dispatch, returns/claims, quality assurance, financial billing, and role-based access control into a single normalized relational database.

### Business Rules
1. **Referential & Domain Integrity:** All stock quantities, order line quantities, and movement counts must be non-negative (`>= 0`); unit prices, costs, and tax rates must be non-negative (`>= 0`); physical capacities, weights, areas, and route distances must be strictly positive (`> 0`).
2. **Hierarchical Storage Addressing:** Every `StorageLocation` belongs to a `WarehouseZone` → `Aisle` → `Rack` → `Shelf` hierarchy within a `Branch` and `Company`.
3. **Auditability & Traceability:** Every stock change is recorded via `StockMovement` + `StockMovementLine`, `InventoryAdjustment` + `AdjustmentLine`, or `InventoryCount` + `InventoryCountLine`, with `SystemLog` and `Audit` trails.
4. **Least-Privilege Access Control:** Users are assigned to scoped operational roles (`WMS Admin`, `Warehouse Manager`, `Inventory Clerk`, `Report Viewer`).

---

## 2. Functional Requirements Across 10 Warehouse & Logistics Domains

| # | Domain | Core Entities | Key Functional Requirements |
|---|--------|---------------|-----------------------------|
| 1 | **Core Auth & RBAC** | `Role`, `Permission`, `UserProfile` | Manage user profiles, employee IDs, role assignments, and least-privilege permissions. |
| 2 | **Organization** | `Company`, `Branch`, `Department` | Model multi-company, multi-branch warehouse facilities and internal departments. |
| 3 | **Human Resources** | `Employee`, `Shift`, `EmployeeSchedule`, `AttendanceRecord`, `LeaveRequest` | Track staff assignments, shift schedules, clock-in/out attendance, and leave approvals. |
| 4 | **Customers & Suppliers** | `Customer`, `Supplier` | Maintain B2B customer credit limits, payment terms, and certified supplier contacts. |
| 5 | **Fleet & Logistics** | `VehicleType`, `Vehicle`, `Trailer`, `Route`, `RouteStop`, `Trip`, `DriverAssignment`, `FuelRecord`, `MaintenanceJob` | Manage vehicle capacities, trailers, multi-stop routes, trip dispatch, fuel logs, and preventive maintenance. |
| 6 | **Product Catalog & Lots** | `ProductCategory`, `Brand`, `ProductVariant`, `Product`, `LotBatch`, `Tag`, `ProductTag` | Maintain hierarchical categories, SKUs, reorder points, max stock levels, and lot/batch expiration dates. |
| 7 | **Storage Hierarchy** | `WarehouseZone`, `Aisle`, `Rack`, `Shelf`, `StorageLocation` | Address physical bins (`Branch-Zone-Aisle-Rack-Shelf`) with pallet/unit capacity limits. |
| 8 | **Inventory Control** | `InventoryCount`, `InventoryCountLine`, `StockMovement`, `StockMovementLine`, `Reservation`, `ReservationLine`, `InventoryAdjustment`, `AdjustmentLine`, `Replenishment`, `ReplenishmentLine` | Execute cycle counts, stock movements, reservations, variance adjustments, and auto-replenishments. |
| 9 | **Inbound, Outbound & Fulfillment** | `PurchaseOrder`, `PurchaseOrderLine`, `SalesOrder`, `SalesOrderLine`, `PickingTask`, `PickingTaskLine`, `PackingTask`, `PackingTaskLine`, `LoadingTask`, `LoadingTaskLine`, `DeliveryNote`, `DeliveryNoteLine`, `Shipment`, `ShipmentLine` | Orchestrate end-to-end PO receiving, SO fulfillment, pick/pack/load workflows, delivery notes, and shipments. |
| 10 | **Returns, Finance, QA & Telemetry** | `ReturnRequest`, `ReturnLine`, `DamageReport`, `DamageLine`, `Warranty`, `CustomerComplaint`, `Invoice`, `InvoiceLine`, `Payment`, `TaxRate`, `TrackingEvent`, `QualityInspection`, `InspectionLine`, `Audit`, `Notification`, `Announcement`, `SystemSetting`, `SystemLog` | Handle RMAs, damage reports, warranties, complaints, invoicing, payments, QA inspections, audits, and system logs. |

---

## 3. Non-Functional Requirements
- **Performance (Physical Schema):** Explicit B-Tree indexes (`Meta.indexes`) on high-traffic `status`, `created_at`, `code`, `sku`, `order_date`, and `expiration_date` columns; `select_related()` in views to prevent N+1 queries.
- **Data Integrity:** 79 database-level `CHECK` constraints + 3 composite `UNIQUE` constraints (`Meta.constraints`) and `PROTECT`/`SET_NULL` foreign-key referential integrity.
- **Security:** Django PBKDF2 password hashing, CSRF protection, and 4 least-privilege RBAC groups.
- **Portability:** Standard SQL views (`sql/views.sql`), portable DQL (`sql/queries.sql`), and documented Oracle/SQL Server `CREATE SYNONYM` and `DCL` scripts (`sql/user_control.sql`).

---

## 4. User Classification & Three-Schema Architecture (Lecture #02)

### Three-Schema Mapping
- **External Schema (View Level):** Role-tailored Django Admin views, Dashboard KPIs, and 6 SQL Views (`inventory_summary`, `shipment_status`, `v_low_stock_alerts`, `v_warehouse_bin_utilization`, `v_supplier_fulfillment_scorecard`, `v_fleet_maintenance_status`).
- **Conceptual Schema (Logical Level):** 76 normalized Django models in `warehouse/models.py` with 150 relationships and 79 `CHECK` constraints.
- **Internal Schema (Physical Level):** SQLite B-Tree tables and 99 explicit indexes in `db.sqlite3`.

### User Classification
| User Category (Lecture #02) | WMS Role / Group | Responsibilities & Access Scope |
|-----------------------------|------------------|--------------------------------|
| **DBA Staff** | `WMS Admin` (`admin`) | Schema migrations, index tuning, backup/recovery, full RBAC and system configuration. |
| **Parametric / Naive Users** | `Inventory Clerk` (`clerk`), `Warehouse Manager` (`manager`) | Execute repetitive daily transactions: cycle counts, stock movements, picking/packing, PO/SO processing. |
| **Casual / End Users** | `Report Viewer` (`viewer`) | Read-only analytical access to Live SQL Reports, SQLite Views, and operational dashboards. |
