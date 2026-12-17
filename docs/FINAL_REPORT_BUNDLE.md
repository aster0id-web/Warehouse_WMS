# Enterprise Warehouse & Logistics Management System (WMS)
## CNC 314 — Database Systems Final Project Report

- **University:** Egypt-Japan University of Science and Technology (E-JUST)
- **Course:** CNC 314 — Database Systems
- **Instructor:** Dr. Mohamed Issa
- **Project:** Enterprise Warehouse & Logistics Management System (WMS)
- **Tech Stack:** Django 6.1.4 + SQLite (db.sqlite3) — 76 Entities, 150 Relationships, 79 CHECK Constraints, 99 Indexes, 6 SQL Views

### Team Members
| # | Student Name | Student ID | Role / Contribution |
|---|---|---|---|
| 1 | *[Team Member 1 Name]* | *[ID-0001]* | Schema Design, ER Modeling (R2) & Constraints |
| 2 | *[Team Member 2 Name]* | *[ID-0002]* | Requirements (R1) & Three-Schema Architecture |
| 3 | *[Team Member 3 Name]* | *[ID-0003]* | Normalization & Data Dictionary (R3) |
| 4 | *[Team Member 4 Name]* | *[ID-0004]* | SQL Views, DQL & Relational Algebra (R4) |
| 5 | *[Team Member 5 Name]* | *[ID-0005]* | Django Admin, RBAC & Seeding |
| 6 | *[Team Member 6 Name]* | *[ID-0006]* | Control Tower Dashboard & Live SQL Runner |

> **Note on R2 (ERD):** For the full A3 Landscape Entity-Relationship Diagram (Chen/Elmasri Core SVG + 76-entity domain map + 150-relationship matrix), open and print docs/R2_ERD_A3.html to PDF in A3 Landscape (420mm x 297mm).

---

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


---

# R3: ERM-to-Relational Mapping, Normalization Proof & Complete Data Dictionary
**Course:** CNC 314 — Database Systems (E-JUST, Dr. Mohamed Issa)  
**Schema Size:** 76 Tables, 150 Foreign/M2M Relationships, 79 `CHECK` Constraints, 3 `UNIQUE` Constraints, 99 Explicit Indexes

---

## 1. ERM-to-Relational Mapping (Lecture #05)

| Lecture #05 Step | ER Concept | Mapping Rule Applied | WMS Examples (76 Tables) |
|---|---|---|---|
| **Step 1** | Regular (Strong) Entities | Create relation with all atomic attributes; choose PK (`id`). | `companies`, `branches`, `products` (atomic `length_cm`, `width_cm`, `height_cm`), `customers`, `suppliers`, `vehicles` |
| **Step 2** | Weak Entities | Create relation including PK of identifying owner as FK. | `sales_order_lines` (`sales_order_id`), `purchase_order_lines` (`purchase_order_id`), `invoice_lines` (`invoice_id`), `shipment_lines` (`shipment_id`) |
| **Step 3** | Binary 1:1 Relationships | Place FK + UNIQUE constraint on total-participation side. | `employees.user_profile_id` (1:1 `UserProfile`), `trailers.vehicle_id` (1:1 `Vehicle`) |
| **Step 4** | Binary 1:N Relationships | Place PK of 1-side as FK on N-side (`PROTECT` on financial/legal parents; `SET_NULL` on `created_by`). | `branches.company_id`, `sales_orders.customer_id` (`PROTECT`), `invoices.tax_rate_id` (`PROTECT`), `product_variants.product_id` |
| **Step 5** | Binary M:N Relationships | Create junction relation with FKs to both sides. | `roles_permissions`, `user_profiles_role`, `announcements_target_audience`, `product_tags` |
| **Step 6** | Multivalued Attributes | Separate relation with FK + value attribute. | `ProductTag` (`product_id`, `tag_id`), `Role.permissions` |
| **Step 7** | Recursive Relationships | Self-referencing FK on same table. | `product_categories.parent_id` -> `product_categories.id` |

---

## 2. Normalization Proof: 1NF &rarr; 2NF &rarr; 3NF (Lectures #06 &amp; #07)

### Case A: Order Fulfillment (`SalesOrder` + `SalesOrderLine`)
- **Unnormalized / 1NF:** `OrderFlat(order_number, order_date, customer_id, customer_name, product_id, product_name, quantity, unit_price, total_price)` with composite key `(order_number, product_id)`.
  - *Anomalies:* Repeating `customer_name` on every line causes **update anomaly**; deleting the last line loses order header (**deletion anomaly**).
- **Functional Dependencies (FDs):**
  - `FD1:` `order_number -> order_date, customer_id, customer_name, status, total_amount` (Partial Dependency on `order_number`)
  - `FD2:` `product_id -> product_name, sku` (Partial Dependency on `product_id`)
  - `FD3:` `customer_id -> customer_name, tax_id, credit_limit` (Transitive Dependency via `customer_id`)
  - `FD4:` `(order_number, product_id) -> quantity, unit_price, total_price` (Full Dependency)
- **2NF Decomposition:** Split into `sales_orders(id, order_number, customer_id, ...)` and `sales_order_lines(id, sales_order_id, product_id, quantity, unit_price, total_price)`.
- **3NF Decomposition:** Extract `customers(id, name, tax_id, credit_limit)` and `products(id, sku, name, length_cm, width_cm, height_cm, ...)` so every non-key attribute depends *only* on the key, the whole key, and nothing but the key.

### Case B: Product Catalog (`Product` + `ProductCategory` + `Brand`)
- **1NF Atomicity:** `Product` dimensions are stored as atomic numeric attributes (`length_cm`, `width_cm`, `height_cm`) rather than a composite string.
- **FDs:** `sku -> name, category_id, brand_id, reorder_point`; `category_id -> category_name, parent_id`; `brand_id -> brand_name, country_of_origin`.
- **3NF Result:** `products` stores only `category_id` and `brand_id` FKs, eliminating transitive dependencies.

### Case C: Storage Hierarchy (`StorageLocation` &rarr; `Shelf` &rarr; `Rack` &rarr; `Aisle` &rarr; `WarehouseZone`)
- **FDs:** `location_code -> zone_id, aisle_id, rack_id, shelf_id`; `shelf_id -> capacity_units, rack_id`; `rack_id -> capacity_pallets, aisle_id`; `aisle_id -> length_m, zone_id`; `zone_id -> area_sqm, branch_id`.
- **3NF Result:** Separating each physical level prevents update anomalies when a zone's `area_sqm` or rack's `capacity_pallets` changes.

### Architectural Design Notes (Lecture #03)
- **Semi-Structured Extension (`ProductVariant.attributes`):** Stored as a `JSONField` to accommodate heterogeneous variant metadata (color, voltage, grade) without sparse EAV tables.
- **Materialized Derived Attributes:** Persisted totals (`SalesOrder.subtotal`, `SalesOrder.total_amount`, `StockMovementLine.total_value`, `InventoryCountLine.variance`) are materialized derived attributes maintained at transaction time for O(1) reporting reads.

---

## 3. Complete Data Dictionary (All 76 Tables)

### 1. `roles` (`Role` — Operations, HR & Logs)
- **Primary Key:** `id`
- **Foreign Keys:** None
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_roles_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(50)` | NO | UNIQUE |
| `description` | `varchar(200)` | NO | - |
| `created_at` | `datetime` | NO | - |

### 2. `permissions` (`Permission` — Operations, HR & Logs)
- **Primary Key:** `id`
- **Foreign Keys:** None
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(100)` | NO | UNIQUE |
| `codename` | `varchar(50)` | NO | UNIQUE |
| `description` | `varchar(200)` | NO | - |
| `content_type` | `varchar(100)` | NO | - |

### 3. `user_profiles` (`UserProfile` — Operations, HR & Logs)
- **Primary Key:** `id`
- **Foreign Keys:** `user -> auth_user(id) [on_delete=CASCADE]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_user_profiles_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `user_id` | `integer` | NO | UNIQUE, FK -> `auth_user` (CASCADE) |
| `employee_id` | `varchar(20)` | YES | UNIQUE |
| `phone` | `varchar(20)` | NO | - |
| `email_verified` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |
| `updated_at` | `datetime` | NO | - |

### 4. `companies` (`Company` — Warehouses & Storage)
- **Primary Key:** `id`
- **Foreign Keys:** None
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_companies_code`, `idx_companies_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(100)` | NO | UNIQUE |
| `code` | `varchar(20)` | NO | UNIQUE |
| `description` | `varchar(500)` | NO | - |
| `address` | `text` | NO | - |
| `phone` | `varchar(30)` | NO | - |
| `email` | `varchar(100)` | NO | - |
| `website` | `varchar(200)` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 5. `branches` (`Branch` — Warehouses & Storage)
- **Primary Key:** `id`
- **Foreign Keys:** `company -> companies(id) [on_delete=CASCADE]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_branches_code`, `idx_branches_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(100)` | NO | - |
| `company_id` | `bigint` | NO | FK -> `companies` (CASCADE) |
| `code` | `varchar(20)` | NO | - |
| `address` | `text` | NO | - |
| `phone` | `varchar(30)` | NO | - |
| `email` | `varchar(100)` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 6. `departments` (`Department` — Warehouses & Storage)
- **Primary Key:** `id`
- **Foreign Keys:** `branch -> branches(id) [on_delete=CASCADE]`, `head -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_departments_code`, `idx_departments_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(100)` | NO | - |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `code` | `varchar(20)` | NO | - |
| `description` | `varchar(500)` | NO | - |
| `head_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 7. `employees` (`Employee` — Operations, HR & Logs)
- **Primary Key:** `id`
- **Foreign Keys:** `user_profile -> user_profiles(id) [on_delete=CASCADE]`, `branch -> branches(id) [on_delete=CASCADE]`, `department -> departments(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_employees_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `user_profile_id` | `bigint` | NO | UNIQUE, FK -> `user_profiles` (CASCADE) |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `department_id` | `bigint` | YES | FK -> `departments` (SET_NULL) |
| `position` | `varchar(100)` | NO | - |
| `employment_type` | `varchar(20)` | NO | - |
| `hire_date` | `date` | NO | - |
| `termination_date` | `date` | YES | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |
| `updated_at` | `datetime` | NO | - |

### 8. `shifts` (`Shift` — Operations, HR & Logs)
- **Primary Key:** `id`
- **Foreign Keys:** None
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_shifts_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(50)` | NO | UNIQUE |
| `start_time` | `time` | NO | - |
| `end_time` | `time` | NO | - |
| `description` | `varchar(200)` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 9. `employee_schedules` (`EmployeeSchedule` — Operations, HR & Logs)
- **Primary Key:** `id`
- **Foreign Keys:** `employee -> employees(id) [on_delete=CASCADE]`, `shift -> shifts(id) [on_delete=CASCADE]`
- **Constraints:** `uq_employee_schedule_emp_shift_date`
- **Indexes:** `idx_employee_sched_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `employee_id` | `bigint` | NO | FK -> `employees` (CASCADE) |
| `shift_id` | `bigint` | NO | FK -> `shifts` (CASCADE) |
| `date` | `date` | NO | - |
| `is_working` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 10. `customers` (`Customer` — Outbound & Fulfillment)
- **Primary Key:** `id`
- **Foreign Keys:** None
- **Constraints:** `chk_customers_credit_limit_gte0`
- **Indexes:** `idx_customers_code`, `idx_customers_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(100)` | NO | UNIQUE |
| `code` | `varchar(20)` | NO | UNIQUE |
| `description` | `varchar(500)` | NO | - |
| `address` | `text` | NO | - |
| `phone` | `varchar(30)` | NO | - |
| `email` | `varchar(100)` | NO | - |
| `tax_id` | `varchar(50)` | NO | UNIQUE |
| `credit_limit` | `decimal` | NO | - |
| `payment_terms` | `varchar(50)` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 11. `suppliers` (`Supplier` — Inbound & Procurement)
- **Primary Key:** `id`
- **Foreign Keys:** None
- **Constraints:** `chk_suppliers_credit_limit_gte0`
- **Indexes:** `idx_suppliers_code`, `idx_suppliers_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(100)` | NO | UNIQUE |
| `code` | `varchar(20)` | NO | UNIQUE |
| `description` | `varchar(500)` | NO | - |
| `address` | `text` | NO | - |
| `phone` | `varchar(30)` | NO | - |
| `email` | `varchar(100)` | NO | - |
| `tax_id` | `varchar(50)` | NO | UNIQUE |
| `contact_person` | `varchar(100)` | NO | - |
| `payment_terms` | `varchar(50)` | NO | - |
| `credit_limit` | `decimal` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 12. `vehicle_types` (`VehicleType` — Fleet & Logistics)
- **Primary Key:** `id`
- **Foreign Keys:** None
- **Constraints:** `chk_vehicle_types_max_load_capacity_gt0`
- **Indexes:** `idx_vehicle_types_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(50)` | NO | UNIQUE |
| `description` | `varchar(200)` | NO | - |
| `max_load_capacity` | `decimal` | YES | - |
| `created_at` | `datetime` | NO | - |

### 13. `vehicles` (`Vehicle` — Fleet & Logistics)
- **Primary Key:** `id`
- **Foreign Keys:** `vehicle_type -> vehicle_types(id) [on_delete=CASCADE]`
- **Constraints:** `chk_vehicles_purchase_cost_gte0`
- **Indexes:** `idx_vehicles_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `vehicle_type_id` | `bigint` | NO | FK -> `vehicle_types` (CASCADE) |
| `license_plate` | `varchar(20)` | NO | UNIQUE |
| `brand` | `varchar(100)` | NO | - |
| `model` | `varchar(100)` | NO | - |
| `year` | `integer` | YES | - |
| `color` | `varchar(30)` | NO | - |
| `vin` | `varchar(50)` | NO | UNIQUE |
| `registration_number` | `varchar(50)` | NO | UNIQUE |
| `is_active` | `bool` | NO | - |
| `purchased_date` | `date` | YES | - |
| `purchase_cost` | `decimal` | YES | - |
| `created_at` | `datetime` | NO | - |

### 14. `trailers` (`Trailer` — Fleet & Logistics)
- **Primary Key:** `id`
- **Foreign Keys:** `vehicle -> vehicles(id) [on_delete=CASCADE]`
- **Constraints:** `chk_trailers_length_feet_gt0`, `chk_trailers_capacity_pallets_gt0`
- **Indexes:** `idx_trailers_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `vehicle_id` | `bigint` | NO | UNIQUE, FK -> `vehicles` (CASCADE) |
| `trailer_type` | `varchar(50)` | NO | - |
| `length_feet` | `integer` | YES | - |
| `capacity_pallets` | `integer` | YES | - |
| `serial_number` | `varchar(50)` | NO | UNIQUE |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 15. `routes` (`Route` — Fleet & Logistics)
- **Primary Key:** `id`
- **Foreign Keys:** `origin_branch -> branches(id) [on_delete=CASCADE]`, `destination_branch -> branches(id) [on_delete=CASCADE]`
- **Constraints:** `chk_routes_distance_km_gt0`, `chk_routes_estimated_duration_min_gt0`
- **Indexes:** `idx_routes_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(100)` | NO | UNIQUE |
| `description` | `varchar(500)` | NO | - |
| `origin_branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `destination_branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `distance_km` | `decimal` | NO | - |
| `estimated_duration_min` | `integer` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 16. `route_stops` (`RouteStop` — Fleet & Logistics)
- **Primary Key:** `id`
- **Foreign Keys:** `route -> routes(id) [on_delete=CASCADE]`
- **Constraints:** `chk_route_stops_sequence_gt0`
- **Indexes:** `idx_route_stops_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `route_id` | `bigint` | NO | FK -> `routes` (CASCADE) |
| `stop_name` | `varchar(100)` | NO | - |
| `address` | `text` | NO | - |
| `sequence` | `integer` | NO | - |
| `is_required` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 17. `trips` (`Trip` — Fleet & Logistics)
- **Primary Key:** `id`
- **Foreign Keys:** `vehicle -> vehicles(id) [on_delete=CASCADE]`, `route -> routes(id) [on_delete=CASCADE]`, `driver -> employees(id) [on_delete=CASCADE]`, `trailer -> trailers(id) [on_delete=SET_NULL]`
- **Constraints:** `chk_trips_fuel_cost_gte0`
- **Indexes:** `idx_trips_status`, `idx_trips_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `vehicle_id` | `bigint` | NO | FK -> `vehicles` (CASCADE) |
| `route_id` | `bigint` | NO | FK -> `routes` (CASCADE) |
| `driver_id` | `bigint` | NO | FK -> `employees` (CASCADE) |
| `trailer_id` | `bigint` | YES | FK -> `trailers` (SET_NULL) |
| `departure_time` | `datetime` | NO | - |
| `arrival_time` | `datetime` | YES | - |
| `status` | `varchar(20)` | NO | - |
| `actual_distance_km` | `decimal` | YES | - |
| `fuel_used_liters` | `decimal` | YES | - |
| `fuel_cost` | `decimal` | YES | - |
| `notes` | `text` | NO | - |
| `created_at` | `datetime` | NO | - |
| `updated_at` | `datetime` | NO | - |

### 18. `driver_assignments` (`DriverAssignment` — Fleet & Logistics)
- **Primary Key:** `id`
- **Foreign Keys:** `employee -> employees(id) [on_delete=CASCADE]`, `trip -> trips(id) [on_delete=CASCADE]`
- **Constraints:** `uq_driver_assignment_emp_trip`
- **Indexes:** `idx_driver_assignm_status`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `employee_id` | `bigint` | NO | FK -> `employees` (CASCADE) |
| `trip_id` | `bigint` | NO | FK -> `trips` (CASCADE) |
| `assigned_at` | `datetime` | NO | - |
| `status` | `varchar(20)` | NO | - |

### 19. `fuel_records` (`FuelRecord` — Fleet & Logistics)
- **Primary Key:** `id`
- **Foreign Keys:** `trip -> trips(id) [on_delete=CASCADE]`
- **Constraints:** `chk_fuel_records_cost_gte0`, `chk_fuel_records_price_per_liter_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `trip_id` | `bigint` | NO | FK -> `trips` (CASCADE) |
| `liters` | `decimal` | NO | - |
| `cost` | `decimal` | NO | - |
| `price_per_liter` | `decimal` | NO | - |
| `date_recorded` | `datetime` | NO | - |
| `station_name` | `varchar(100)` | NO | - |
| `location` | `varchar(200)` | NO | - |

### 20. `maintenance_jobs` (`MaintenanceJob` — Fleet & Logistics)
- **Primary Key:** `id`
- **Foreign Keys:** `vehicle -> vehicles(id) [on_delete=CASCADE]`
- **Constraints:** `chk_maintenance_jobs_cost_gte0`
- **Indexes:** `idx_maintenance_jo_scheduled_`, `idx_maintenance_jo_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `vehicle_id` | `bigint` | NO | FK -> `vehicles` (CASCADE) |
| `description` | `varchar(500)` | NO | - |
| `job_type` | `varchar(50)` | NO | - |
| `scheduled_date` | `date` | NO | - |
| `completed_date` | `date` | YES | - |
| `cost` | `decimal` | YES | - |
| `mileage_at_service` | `integer` | YES | - |
| `mechanic` | `varchar(100)` | NO | - |
| `is_completed` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 21. `product_categories` (`ProductCategory` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `parent -> product_categories(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_product_catego_code`, `idx_product_catego_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(100)` | NO | UNIQUE |
| `code` | `varchar(20)` | NO | UNIQUE |
| `description` | `varchar(500)` | NO | - |
| `parent_id` | `bigint` | YES | FK -> `product_categories` (SET_NULL) |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 22. `brands` (`Brand` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** None
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_brands_code`, `idx_brands_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(100)` | NO | UNIQUE |
| `code` | `varchar(20)` | NO | UNIQUE |
| `country_of_origin` | `varchar(100)` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 23. `product_variants` (`ProductVariant` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `product -> products(id) [on_delete=CASCADE]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_product_varian_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `product_id` | `bigint` | YES | FK -> `products` (CASCADE) |
| `name` | `varchar(100)` | NO | - |
| `sku_suffix` | `varchar(20)` | NO | UNIQUE |
| `attributes` | `text` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 24. `products` (`Product` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `brand -> brands(id) [on_delete=SET_NULL]`, `category -> product_categories(id) [on_delete=CASCADE]`
- **Constraints:** `chk_products_weight_per_unit_gt0`, `chk_products_length_cm_gte0`, `chk_products_width_cm_gte0`, `chk_products_height_cm_gte0`, `chk_products_reorder_point_gte0`, `chk_products_max_stock_level_gte0`, `chk_products_max_gte_reorder`
- **Indexes:** `idx_products_sku`, `idx_products_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `sku` | `varchar(50)` | NO | UNIQUE |
| `name` | `varchar(200)` | NO | - |
| `description` | `text` | NO | - |
| `brand_id` | `bigint` | YES | FK -> `brands` (SET_NULL) |
| `category_id` | `bigint` | NO | FK -> `product_categories` (CASCADE) |
| `unit_of_measure` | `varchar(20)` | NO | - |
| `weight_per_unit` | `decimal` | YES | - |
| `length_cm` | `decimal` | YES | - |
| `width_cm` | `decimal` | YES | - |
| `height_cm` | `decimal` | YES | - |
| `reorder_point` | `integer` | NO | - |
| `max_stock_level` | `integer` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 25. `lots_batches` (`LotBatch` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `product -> products(id) [on_delete=CASCADE]`
- **Constraints:** `chk_lots_batches_quantity_gte0`
- **Indexes:** `idx_lots_batches_expiration`, `idx_lots_batches_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `lot_number` | `varchar(50)` | NO | - |
| `batch_number` | `varchar(50)` | NO | - |
| `production_date` | `date` | NO | - |
| `expiration_date` | `date` | YES | - |
| `quantity` | `integer` | NO | - |
| `country_of_origin` | `varchar(100)` | NO | - |
| `received_date` | `date` | YES | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 26. `warehouse_zones` (`WarehouseZone` — Warehouses & Storage)
- **Primary Key:** `id`
- **Foreign Keys:** `branch -> branches(id) [on_delete=CASCADE]`
- **Constraints:** `chk_warehouse_zones_area_sqm_gt0`
- **Indexes:** `idx_warehouse_zone_code`, `idx_warehouse_zone_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(100)` | NO | - |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `code` | `varchar(20)` | NO | - |
| `description` | `varchar(500)` | NO | - |
| `area_sqm` | `decimal` | YES | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 27. `aisles` (`Aisle` — Warehouses & Storage)
- **Primary Key:** `id`
- **Foreign Keys:** `zone -> warehouse_zones(id) [on_delete=CASCADE]`
- **Constraints:** `chk_aisles_length_m_gt0`
- **Indexes:** `idx_aisles_code`, `idx_aisles_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `zone_id` | `bigint` | NO | FK -> `warehouse_zones` (CASCADE) |
| `code` | `varchar(20)` | NO | - |
| `length_m` | `decimal` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 28. `racks` (`Rack` — Warehouses & Storage)
- **Primary Key:** `id`
- **Foreign Keys:** `aisle -> aisles(id) [on_delete=CASCADE]`
- **Constraints:** `chk_racks_level_gt0`, `chk_racks_capacity_pallets_gt0`
- **Indexes:** `idx_racks_level`, `idx_racks_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `aisle_id` | `bigint` | NO | FK -> `aisles` (CASCADE) |
| `level` | `integer` | NO | - |
| `position` | `varchar(20)` | NO | - |
| `capacity_pallets` | `integer` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 29. `shelves` (`Shelf` — Warehouses & Storage)
- **Primary Key:** `id`
- **Foreign Keys:** `rack -> racks(id) [on_delete=CASCADE]`
- **Constraints:** `chk_shelves_level_gt0`, `chk_shelves_capacity_units_gt0`
- **Indexes:** `idx_shelves_level`, `idx_shelves_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `rack_id` | `bigint` | NO | FK -> `racks` (CASCADE) |
| `level` | `integer` | NO | - |
| `position` | `varchar(20)` | NO | - |
| `capacity_units` | `integer` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 30. `storage_locations` (`StorageLocation` — Warehouses & Storage)
- **Primary Key:** `id`
- **Foreign Keys:** `zone -> warehouse_zones(id) [on_delete=CASCADE]`, `aisle -> aisles(id) [on_delete=CASCADE]`, `rack -> racks(id) [on_delete=CASCADE]`, `shelf -> shelves(id) [on_delete=CASCADE]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_storage_locati_code`, `idx_storage_locati_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `zone_id` | `bigint` | NO | FK -> `warehouse_zones` (CASCADE) |
| `aisle_id` | `bigint` | NO | FK -> `aisles` (CASCADE) |
| `rack_id` | `bigint` | NO | FK -> `racks` (CASCADE) |
| `shelf_id` | `bigint` | NO | FK -> `shelves` (CASCADE) |
| `code` | `varchar(50)` | NO | UNIQUE |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 31. `inventory_counts` (`InventoryCount` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `branch -> branches(id) [on_delete=CASCADE]`, `zone -> warehouse_zones(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_inventory_coun_count_date`, `idx_inventory_coun_status`, `idx_inventory_coun_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(100)` | NO | - |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `zone_id` | `bigint` | YES | FK -> `warehouse_zones` (SET_NULL) |
| `count_date` | `date` | NO | - |
| `status` | `varchar(20)` | NO | - |
| `notes` | `text` | NO | - |
| `created_at` | `datetime` | NO | - |
| `completed_at` | `datetime` | YES | - |

### 32. `inventory_count_lines` (`InventoryCountLine` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `count -> inventory_counts(id) [on_delete=CASCADE]`, `storage_location -> storage_locations(id) [on_delete=CASCADE]`, `checked_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** `chk_inventory_count_lines_expected_quantity_gte0`, `chk_inventory_count_lines_actual_quantity_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `count_id` | `bigint` | NO | FK -> `inventory_counts` (CASCADE) |
| `storage_location_id` | `bigint` | NO | FK -> `storage_locations` (CASCADE) |
| `expected_quantity` | `integer` | NO | - |
| `actual_quantity` | `integer` | NO | - |
| `variance` | `integer` | YES | - |
| `variance_percentage` | `decimal` | YES | - |
| `notes` | `varchar(200)` | NO | - |
| `checked_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |

### 33. `stock_movements` (`StockMovement` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `branch -> branches(id) [on_delete=CASCADE]`, `created_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_stock_movement_reference_`, `idx_stock_movement_status`, `idx_stock_movement_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `reference_number` | `varchar(50)` | NO | UNIQUE |
| `movement_type` | `varchar(20)` | NO | - |
| `status` | `varchar(20)` | NO | - |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `created_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `created_at` | `datetime` | NO | - |

### 34. `stock_movement_lines` (`StockMovementLine` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `movement -> stock_movements(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=CASCADE]`, `storage_location -> storage_locations(id) [on_delete=CASCADE]`
- **Constraints:** `chk_stock_movement_lines_quantity_gte0`, `chk_stock_movement_lines_previous_quantity_gte0`, `chk_stock_movement_lines_new_quantity_gte0`, `chk_stock_movement_lines_unit_cost_gte0`, `chk_stock_movement_lines_total_value_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `movement_id` | `bigint` | NO | FK -> `stock_movements` (CASCADE) |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `storage_location_id` | `bigint` | NO | FK -> `storage_locations` (CASCADE) |
| `quantity` | `integer` | NO | - |
| `previous_quantity` | `integer` | NO | - |
| `new_quantity` | `integer` | NO | - |
| `unit_cost` | `decimal` | YES | - |
| `total_value` | `decimal` | YES | - |

### 35. `reservations` (`Reservation` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `created_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_reservations_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `reservation_id` | `varchar(50)` | NO | UNIQUE |
| `created_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `created_at` | `datetime` | NO | - |
| `confirmed_at` | `datetime` | YES | - |
| `cancelled_at` | `datetime` | YES | - |

### 36. `reservation_lines` (`ReservationLine` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `reservation -> reservations(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=CASCADE]`, `storage_location -> storage_locations(id) [on_delete=CASCADE]`
- **Constraints:** `chk_reservation_lines_quantity_reserved_gte0`, `chk_reservation_lines_quantity_allocated_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `reservation_id` | `bigint` | NO | FK -> `reservations` (CASCADE) |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `storage_location_id` | `bigint` | NO | FK -> `storage_locations` (CASCADE) |
| `quantity_reserved` | `integer` | NO | - |
| `quantity_allocated` | `integer` | NO | - |
| `order_ref` | `varchar(100)` | NO | - |

### 37. `inventory_adjustments` (`InventoryAdjustment` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `branch -> branches(id) [on_delete=CASCADE]`, `adjusted_by -> user_profiles(id) [on_delete=CASCADE]`, `approved_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_inventory_adju_status`, `idx_inventory_adju_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `adjustment_id` | `varchar(50)` | NO | UNIQUE |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `adjustment_type` | `varchar(30)` | NO | - |
| `reason` | `varchar(200)` | NO | - |
| `status` | `varchar(20)` | NO | - |
| `adjusted_by_id` | `bigint` | NO | FK -> `user_profiles` (CASCADE) |
| `approved_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `created_at` | `datetime` | NO | - |
| `approved_at` | `datetime` | YES | - |

### 38. `adjustment_lines` (`AdjustmentLine` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `adjustment -> inventory_adjustments(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=CASCADE]`, `storage_location -> storage_locations(id) [on_delete=CASCADE]`
- **Constraints:** `chk_adjustment_lines_old_quantity_gte0`, `chk_adjustment_lines_new_quantity_gte0`, `chk_adjustment_lines_unit_cost_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `adjustment_id` | `bigint` | NO | FK -> `inventory_adjustments` (CASCADE) |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `storage_location_id` | `bigint` | NO | FK -> `storage_locations` (CASCADE) |
| `old_quantity` | `integer` | NO | - |
| `new_quantity` | `integer` | NO | - |
| `reason_detail` | `varchar(200)` | NO | - |
| `unit_cost` | `decimal` | YES | - |

### 39. `replenishments` (`Replenishment` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `branch -> branches(id) [on_delete=CASCADE]`, `created_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_replenishments_status`, `idx_replenishments_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `replenishment_id` | `varchar(50)` | NO | UNIQUE |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `replenishment_type` | `varchar(20)` | NO | - |
| `status` | `varchar(20)` | NO | - |
| `created_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `created_at` | `datetime` | NO | - |
| `completed_at` | `datetime` | YES | - |

### 40. `replenishment_lines` (`ReplenishmentLine` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `replenishment -> replenishments(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=CASCADE]`, `storage_location -> storage_locations(id) [on_delete=CASCADE]`
- **Constraints:** `chk_replenishment_lines_quantity_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `replenishment_id` | `bigint` | NO | FK -> `replenishments` (CASCADE) |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `storage_location_id` | `bigint` | NO | FK -> `storage_locations` (CASCADE) |
| `quantity` | `integer` | NO | - |
| `reason` | `varchar(200)` | NO | - |

### 41. `purchase_orders` (`PurchaseOrder` — Inbound & Procurement)
- **Primary Key:** `id`
- **Foreign Keys:** `supplier -> suppliers(id) [on_delete=PROTECT]`, `branch -> branches(id) [on_delete=CASCADE]`, `created_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** `chk_purchase_orders_total_amount_gte0`, `chk_purchase_orders_tax_amount_gte0`
- **Indexes:** `idx_purchase_order_status`, `idx_purchase_order_order_date`, `idx_purchase_order_expected_d`, `idx_purchase_order_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `po_number` | `varchar(50)` | NO | UNIQUE |
| `supplier_id` | `bigint` | NO | FK -> `suppliers` (PROTECT) |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `status` | `varchar(20)` | NO | - |
| `order_date` | `date` | NO | - |
| `expected_delivery` | `date` | YES | - |
| `delivered_date` | `date` | YES | - |
| `total_amount` | `decimal` | NO | - |
| `tax_amount` | `decimal` | NO | - |
| `notes` | `text` | NO | - |
| `created_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `created_at` | `datetime` | NO | - |
| `approved_at` | `datetime` | YES | - |

### 42. `purchase_order_lines` (`PurchaseOrderLine` — Inbound & Procurement)
- **Primary Key:** `id`
- **Foreign Keys:** `purchase_order -> purchase_orders(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=CASCADE]`
- **Constraints:** `chk_purchase_order_lines_quantity_ordered_gte0`, `chk_purchase_order_lines_quantity_received_gte0`, `chk_purchase_order_lines_unit_price_gte0`, `chk_purchase_order_lines_total_price_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `purchase_order_id` | `bigint` | NO | FK -> `purchase_orders` (CASCADE) |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `quantity_ordered` | `integer` | NO | - |
| `quantity_received` | `integer` | NO | - |
| `unit_price` | `decimal` | NO | - |
| `total_price` | `decimal` | NO | - |
| `expected_date` | `date` | YES | - |

### 43. `shipments` (`Shipment` — Outbound & Fulfillment)
- **Primary Key:** `id`
- **Foreign Keys:** `customer -> customers(id) [on_delete=CASCADE]`, `branch -> branches(id) [on_delete=CASCADE]`, `vehicle -> vehicles(id) [on_delete=SET_NULL]`, `route -> routes(id) [on_delete=SET_NULL]`, `created_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** `chk_shipments_total_weight_gt0`, `chk_shipments_total_volume_gt0`
- **Indexes:** `idx_shipments_shipment_i`, `idx_shipments_status`, `idx_shipments_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `shipment_id` | `varchar(50)` | NO | UNIQUE |
| `customer_id` | `bigint` | NO | FK -> `customers` (CASCADE) |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `shipment_type` | `varchar(20)` | NO | - |
| `status` | `varchar(20)` | NO | - |
| `vehicle_id` | `bigint` | YES | FK -> `vehicles` (SET_NULL) |
| `route_id` | `bigint` | YES | FK -> `routes` (SET_NULL) |
| `scheduled_departure` | `datetime` | YES | - |
| `actual_departure` | `datetime` | YES | - |
| `scheduled_arrival` | `datetime` | YES | - |
| `actual_arrival` | `datetime` | YES | - |
| `total_weight` | `decimal` | YES | - |
| `total_volume` | `decimal` | YES | - |
| `notes` | `text` | NO | - |
| `created_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `created_at` | `datetime` | NO | - |
| `delivered_at` | `datetime` | YES | - |

### 44. `shipment_lines` (`ShipmentLine` — Outbound & Fulfillment)
- **Primary Key:** `id`
- **Foreign Keys:** `shipment -> shipments(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=CASCADE]`, `warehouse_location -> storage_locations(id) [on_delete=SET_NULL]`
- **Constraints:** `chk_shipment_lines_quantity_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `shipment_id` | `bigint` | NO | FK -> `shipments` (CASCADE) |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `quantity` | `integer` | NO | - |
| `unit` | `varchar(20)` | NO | - |
| `warehouse_location_id` | `bigint` | YES | FK -> `storage_locations` (SET_NULL) |
| `notes` | `varchar(200)` | NO | - |

### 45. `sales_orders` (`SalesOrder` — Outbound & Fulfillment)
- **Primary Key:** `id`
- **Foreign Keys:** `customer -> customers(id) [on_delete=PROTECT]`, `branch -> branches(id) [on_delete=CASCADE]`, `created_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** `chk_sales_orders_subtotal_gte0`, `chk_sales_orders_tax_amount_gte0`, `chk_sales_orders_total_amount_gte0`, `chk_sales_orders_discount_percent_gte0`, `chk_sales_orders_discount_pct_lte100`
- **Indexes:** `idx_sales_orders_order_numb`, `idx_sales_orders_status`, `idx_sales_orders_order_date`, `idx_sales_orders_expected_d`, `idx_sales_orders_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `order_number` | `varchar(50)` | NO | UNIQUE |
| `customer_id` | `bigint` | NO | FK -> `customers` (PROTECT) |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `status` | `varchar(20)` | NO | - |
| `order_date` | `date` | NO | - |
| `expected_delivery` | `date` | YES | - |
| `delivered_date` | `datetime` | YES | - |
| `subtotal` | `decimal` | NO | - |
| `tax_amount` | `decimal` | NO | - |
| `total_amount` | `decimal` | NO | - |
| `discount_percent` | `decimal` | NO | - |
| `payment_term` | `varchar(30)` | NO | - |
| `notes` | `text` | NO | - |
| `created_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `created_at` | `datetime` | NO | - |
| `delivered_at` | `datetime` | YES | - |

### 46. `sales_order_lines` (`SalesOrderLine` — Outbound & Fulfillment)
- **Primary Key:** `id`
- **Foreign Keys:** `sales_order -> sales_orders(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=CASCADE]`, `warehouse_location -> storage_locations(id) [on_delete=SET_NULL]`
- **Constraints:** `chk_sales_order_lines_quantity_gte0`, `chk_sales_order_lines_unit_price_gte0`, `chk_sales_order_lines_total_price_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `sales_order_id` | `bigint` | NO | FK -> `sales_orders` (CASCADE) |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `quantity` | `integer` | NO | - |
| `unit_price` | `decimal` | NO | - |
| `total_price` | `decimal` | NO | - |
| `warehouse_location_id` | `bigint` | YES | FK -> `storage_locations` (SET_NULL) |
| `notes` | `varchar(200)` | NO | - |

### 47. `picking_tasks` (`PickingTask` — Outbound & Fulfillment)
- **Primary Key:** `id`
- **Foreign Keys:** `sales_order -> sales_orders(id) [on_delete=CASCADE]`, `branch -> branches(id) [on_delete=CASCADE]`, `created_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_picking_tasks_status`, `idx_picking_tasks_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `task_id` | `varchar(50)` | NO | UNIQUE |
| `sales_order_id` | `bigint` | NO | FK -> `sales_orders` (CASCADE) |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `status` | `varchar(20)` | NO | - |
| `priority` | `varchar(10)` | NO | - |
| `created_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `started_at` | `datetime` | YES | - |
| `completed_at` | `datetime` | YES | - |
| `created_at` | `datetime` | NO | - |

### 48. `picking_task_lines` (`PickingTaskLine` — Outbound & Fulfillment)
- **Primary Key:** `id`
- **Foreign Keys:** `picking_task -> picking_tasks(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=CASCADE]`, `storage_location -> storage_locations(id) [on_delete=SET_NULL]`
- **Constraints:** `chk_picking_task_lines_quantity_to_pick_gte0`, `chk_picking_task_lines_quantity_picked_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `picking_task_id` | `bigint` | NO | FK -> `picking_tasks` (CASCADE) |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `quantity_to_pick` | `integer` | NO | - |
| `quantity_picked` | `integer` | NO | - |
| `storage_location_id` | `bigint` | YES | FK -> `storage_locations` (SET_NULL) |
| `notes` | `varchar(200)` | NO | - |

### 49. `packing_tasks` (`PackingTask` — Outbound & Fulfillment)
- **Primary Key:** `id`
- **Foreign Keys:** `shipment -> shipments(id) [on_delete=CASCADE]`, `branch -> branches(id) [on_delete=CASCADE]`, `created_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_packing_tasks_status`, `idx_packing_tasks_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `task_id` | `varchar(50)` | NO | UNIQUE |
| `shipment_id` | `bigint` | NO | FK -> `shipments` (CASCADE) |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `status` | `varchar(20)` | NO | - |
| `created_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `started_at` | `datetime` | YES | - |
| `completed_at` | `datetime` | YES | - |
| `created_at` | `datetime` | NO | - |

### 50. `packing_task_lines` (`PackingTaskLine` — Outbound & Fulfillment)
- **Primary Key:** `id`
- **Foreign Keys:** `packing_task -> packing_tasks(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=CASCADE]`, `storage_location -> storage_locations(id) [on_delete=SET_NULL]`
- **Constraints:** `chk_packing_task_lines_quantity_to_pack_gte0`, `chk_packing_task_lines_quantity_packed_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `packing_task_id` | `bigint` | NO | FK -> `packing_tasks` (CASCADE) |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `quantity_to_pack` | `integer` | NO | - |
| `quantity_packed` | `integer` | NO | - |
| `storage_location_id` | `bigint` | YES | FK -> `storage_locations` (SET_NULL) |
| `notes` | `varchar(200)` | NO | - |

### 51. `loading_tasks` (`LoadingTask` — Outbound & Fulfillment)
- **Primary Key:** `id`
- **Foreign Keys:** `shipment -> shipments(id) [on_delete=CASCADE]`, `branch -> branches(id) [on_delete=CASCADE]`, `created_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_loading_tasks_status`, `idx_loading_tasks_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `task_id` | `varchar(50)` | NO | UNIQUE |
| `shipment_id` | `bigint` | NO | FK -> `shipments` (CASCADE) |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `status` | `varchar(20)` | NO | - |
| `created_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `started_at` | `datetime` | YES | - |
| `completed_at` | `datetime` | YES | - |
| `created_at` | `datetime` | NO | - |

### 52. `loading_task_lines` (`LoadingTaskLine` — Outbound & Fulfillment)
- **Primary Key:** `id`
- **Foreign Keys:** `loading_task -> loading_tasks(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=CASCADE]`, `storage_location -> storage_locations(id) [on_delete=SET_NULL]`
- **Constraints:** `chk_loading_task_lines_quantity_to_load_gte0`, `chk_loading_task_lines_quantity_loaded_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `loading_task_id` | `bigint` | NO | FK -> `loading_tasks` (CASCADE) |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `quantity_to_load` | `integer` | NO | - |
| `quantity_loaded` | `integer` | NO | - |
| `storage_location_id` | `bigint` | YES | FK -> `storage_locations` (SET_NULL) |
| `notes` | `varchar(200)` | NO | - |

### 53. `delivery_notes` (`DeliveryNote` — Outbound & Fulfillment)
- **Primary Key:** `id`
- **Foreign Keys:** `sales_order -> sales_orders(id) [on_delete=CASCADE]`, `branch -> branches(id) [on_delete=CASCADE]`, `delivered_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_delivery_notes_status`, `idx_delivery_notes_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `delivery_note_id` | `varchar(50)` | NO | UNIQUE |
| `sales_order_id` | `bigint` | NO | FK -> `sales_orders` (CASCADE) |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `delivered_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `delivery_date` | `datetime` | NO | - |
| `status` | `varchar(20)` | NO | - |
| `notes` | `text` | NO | - |
| `created_at` | `datetime` | NO | - |

### 54. `delivery_note_lines` (`DeliveryNoteLine` — Outbound & Fulfillment)
- **Primary Key:** `id`
- **Foreign Keys:** `delivery_note -> delivery_notes(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=CASCADE]`
- **Constraints:** `chk_delivery_note_lines_quantity_delivered_gte0`, `chk_delivery_note_lines_quantity_ordered_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `delivery_note_id` | `bigint` | NO | FK -> `delivery_notes` (CASCADE) |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `quantity_delivered` | `integer` | NO | - |
| `quantity_ordered` | `integer` | NO | - |
| `notes` | `varchar(200)` | NO | - |

### 55. `return_requests` (`ReturnRequest` — Returns, Finance & CRM)
- **Primary Key:** `id`
- **Foreign Keys:** `customer -> customers(id) [on_delete=PROTECT]`, `sales_order -> sales_orders(id) [on_delete=SET_NULL]`, `branch -> branches(id) [on_delete=CASCADE]`, `processed_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_return_request_status`, `idx_return_request_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `return_id` | `varchar(50)` | NO | UNIQUE |
| `customer_id` | `bigint` | NO | FK -> `customers` (PROTECT) |
| `sales_order_id` | `bigint` | YES | FK -> `sales_orders` (SET_NULL) |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `status` | `varchar(20)` | NO | - |
| `return_reason` | `varchar(200)` | NO | - |
| `return_date` | `date` | NO | - |
| `processed_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `created_at` | `datetime` | NO | - |
| `completed_at` | `datetime` | YES | - |

### 56. `return_lines` (`ReturnLine` — Returns, Finance & CRM)
- **Primary Key:** `id`
- **Foreign Keys:** `return_request -> return_requests(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=CASCADE]`, `storage_location -> storage_locations(id) [on_delete=SET_NULL]`
- **Constraints:** `chk_return_lines_quantity_returned_gte0`, `chk_return_lines_quantity_accepted_gte0`, `chk_return_lines_quantity_rejected_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `return_request_id` | `bigint` | NO | FK -> `return_requests` (CASCADE) |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `quantity_returned` | `integer` | NO | - |
| `quantity_accepted` | `integer` | NO | - |
| `quantity_rejected` | `integer` | NO | - |
| `reason` | `varchar(200)` | NO | - |
| `storage_location_id` | `bigint` | YES | FK -> `storage_locations` (SET_NULL) |
| `notes` | `varchar(200)` | NO | - |

### 57. `damage_reports` (`DamageReport` — Returns, Finance & CRM)
- **Primary Key:** `id`
- **Foreign Keys:** `branch -> branches(id) [on_delete=CASCADE]`, `reported_by -> user_profiles(id) [on_delete=CASCADE]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_damage_reports_status`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `damage_id` | `varchar(50)` | NO | UNIQUE |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `reported_by_id` | `bigint` | NO | FK -> `user_profiles` (CASCADE) |
| `reported_at` | `datetime` | NO | - |
| `status` | `varchar(20)` | NO | - |
| `cause` | `varchar(200)` | NO | - |
| `notes` | `text` | NO | - |

### 58. `damage_lines` (`DamageLine` — Returns, Finance & CRM)
- **Primary Key:** `id`
- **Foreign Keys:** `damage_report -> damage_reports(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=CASCADE]`, `storage_location -> storage_locations(id) [on_delete=SET_NULL]`
- **Constraints:** `chk_damage_lines_quantity_damaged_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `damage_report_id` | `bigint` | NO | FK -> `damage_reports` (CASCADE) |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `quantity_damaged` | `integer` | NO | - |
| `storage_location_id` | `bigint` | YES | FK -> `storage_locations` (SET_NULL) |
| `cause_detail` | `varchar(200)` | NO | - |
| `notes` | `varchar(200)` | NO | - |

### 59. `warranties` (`Warranty` — Returns, Finance & CRM)
- **Primary Key:** `id`
- **Foreign Keys:** `product -> products(id) [on_delete=CASCADE]`, `customer -> customers(id) [on_delete=SET_NULL]`, `branch -> branches(id) [on_delete=CASCADE]`
- **Constraints:** `chk_warranties_end_gte_start`
- **Indexes:** `idx_warranties_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `warranty_id` | `varchar(50)` | NO | UNIQUE |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `customer_id` | `bigint` | YES | FK -> `customers` (SET_NULL) |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `purchase_date` | `date` | YES | - |
| `warranty_start` | `date` | NO | - |
| `warranty_end` | `date` | NO | - |
| `terms` | `text` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 60. `customer_complaints` (`CustomerComplaint` — Returns, Finance & CRM)
- **Primary Key:** `id`
- **Foreign Keys:** `customer -> customers(id) [on_delete=CASCADE]`, `branch -> branches(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=SET_NULL]`, `resolved_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_customer_compl_status`, `idx_customer_compl_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `complaint_id` | `varchar(50)` | NO | UNIQUE |
| `customer_id` | `bigint` | NO | FK -> `customers` (CASCADE) |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `product_id` | `bigint` | YES | FK -> `products` (SET_NULL) |
| `complaint_type` | `varchar(50)` | NO | - |
| `status` | `varchar(20)` | NO | - |
| `description` | `text` | NO | - |
| `resolved_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `resolved_at` | `datetime` | YES | - |
| `created_at` | `datetime` | NO | - |

### 61. `invoices` (`Invoice` — Returns, Finance & CRM)
- **Primary Key:** `id`
- **Foreign Keys:** `sales_order -> sales_orders(id) [on_delete=SET_NULL]`, `purchase_order -> purchase_orders(id) [on_delete=SET_NULL]`, `branch -> branches(id) [on_delete=PROTECT]`, `tax_rate -> tax_rates(id) [on_delete=PROTECT]`, `created_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** `chk_invoices_total_amount_gte0`, `chk_invoices_tax_amount_gte0`, `chk_invoices_due_gte_issue`
- **Indexes:** `idx_invoices_invoice_id`, `idx_invoices_status`, `idx_invoices_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `invoice_id` | `varchar(50)` | NO | UNIQUE |
| `sales_order_id` | `bigint` | YES | FK -> `sales_orders` (SET_NULL) |
| `purchase_order_id` | `bigint` | YES | FK -> `purchase_orders` (SET_NULL) |
| `invoice_type` | `varchar(20)` | NO | - |
| `issue_date` | `date` | NO | - |
| `due_date` | `date` | NO | - |
| `total_amount` | `decimal` | NO | - |
| `tax_amount` | `decimal` | NO | - |
| `status` | `varchar(20)` | NO | - |
| `branch_id` | `bigint` | NO | FK -> `branches` (PROTECT) |
| `tax_rate_id` | `bigint` | YES | FK -> `tax_rates` (PROTECT) |
| `created_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `created_at` | `datetime` | NO | - |
| `paid_at` | `datetime` | YES | - |

### 62. `invoice_lines` (`InvoiceLine` — Returns, Finance & CRM)
- **Primary Key:** `id`
- **Foreign Keys:** `invoice -> invoices(id) [on_delete=CASCADE]`
- **Constraints:** `chk_invoice_lines_quantity_gte0`, `chk_invoice_lines_unit_price_gte0`, `chk_invoice_lines_total_price_gte0`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `invoice_id` | `bigint` | NO | FK -> `invoices` (CASCADE) |
| `description` | `varchar(200)` | NO | - |
| `quantity` | `integer` | NO | - |
| `unit_price` | `decimal` | NO | - |
| `total_price` | `decimal` | NO | - |

### 63. `payments` (`Payment` — Returns, Finance & CRM)
- **Primary Key:** `id`
- **Foreign Keys:** `invoice -> invoices(id) [on_delete=PROTECT]`, `branch -> branches(id) [on_delete=CASCADE]`, `recorded_by -> user_profiles(id) [on_delete=CASCADE]`
- **Constraints:** `chk_payments_amount_gte0`
- **Indexes:** `idx_payments_payment_id`, `idx_payments_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `payment_id` | `varchar(50)` | NO | UNIQUE |
| `invoice_id` | `bigint` | NO | FK -> `invoices` (PROTECT) |
| `amount` | `decimal` | NO | - |
| `payment_method` | `varchar(20)` | NO | - |
| `transaction_id` | `varchar(100)` | NO | UNIQUE |
| `payment_date` | `datetime` | NO | - |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `recorded_by_id` | `bigint` | NO | FK -> `user_profiles` (CASCADE) |
| `created_at` | `datetime` | NO | - |

### 64. `tax_rates` (`TaxRate` — Returns, Finance & CRM)
- **Primary Key:** `id`
- **Foreign Keys:** None
- **Constraints:** `chk_tax_rates_rate_gte0`
- **Indexes:** `idx_tax_rates_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(50)` | NO | - |
| `rate` | `decimal` | NO | - |
| `description` | `varchar(200)` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_at` | `datetime` | NO | - |

### 65. `tracking_events` (`TrackingEvent` — Operations, HR & Logs)
- **Primary Key:** `id`
- **Foreign Keys:** `branch -> branches(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_tracking_event_tracking_n`, `idx_tracking_event_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `tracking_number` | `varchar(50)` | NO | UNIQUE |
| `event_type` | `varchar(20)` | NO | - |
| `description` | `varchar(200)` | NO | - |
| `location` | `varchar(200)` | NO | - |
| `occurred_at` | `datetime` | NO | - |
| `branch_id` | `bigint` | YES | FK -> `branches` (SET_NULL) |
| `related_entity_type` | `varchar(50)` | NO | - |
| `related_entity_id` | `integer` | YES | - |
| `created_at` | `datetime` | NO | - |

### 66. `system_logs` (`SystemLog` — Operations, HR & Logs)
- **Primary Key:** `id`
- **Foreign Keys:** `branch -> branches(id) [on_delete=SET_NULL]`, `user -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_system_logs_level`, `idx_system_logs_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `log_id` | `varchar(50)` | NO | UNIQUE |
| `level` | `varchar(20)` | NO | - |
| `message` | `text` | NO | - |
| `component` | `varchar(100)` | NO | - |
| `branch_id` | `bigint` | YES | FK -> `branches` (SET_NULL) |
| `user_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `created_at` | `datetime` | NO | - |

### 67. `quality_inspections` (`QualityInspection` — Inbound & Procurement)
- **Primary Key:** `id`
- **Foreign Keys:** `branch -> branches(id) [on_delete=CASCADE]`, `inspected_by -> user_profiles(id) [on_delete=CASCADE]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `inspection_id` | `varchar(50)` | NO | UNIQUE |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `inspection_type` | `varchar(20)` | NO | - |
| `related_entity_type` | `varchar(50)` | NO | - |
| `related_entity_id` | `integer` | YES | - |
| `inspected_by_id` | `bigint` | NO | FK -> `user_profiles` (CASCADE) |
| `inspection_date` | `datetime` | NO | - |
| `passed` | `bool` | NO | - |
| `notes` | `text` | NO | - |
| `rework_required` | `bool` | NO | - |

### 68. `inspection_lines` (`InspectionLine` — Inbound & Procurement)
- **Primary Key:** `id`
- **Foreign Keys:** `inspection -> quality_inspections(id) [on_delete=CASCADE]`, `product -> products(id) [on_delete=CASCADE]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `inspection_id` | `bigint` | NO | FK -> `quality_inspections` (CASCADE) |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `test_result` | `varchar(100)` | NO | - |
| `passed` | `bool` | NO | - |
| `notes` | `varchar(200)` | NO | - |

### 69. `audits` (`Audit` — Operations, HR & Logs)
- **Primary Key:** `id`
- **Foreign Keys:** `branch -> branches(id) [on_delete=CASCADE]`, `auditor -> user_profiles(id) [on_delete=CASCADE]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_audits_audit_date`, `idx_audits_status`, `idx_audits_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `audit_id` | `varchar(50)` | NO | UNIQUE |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `audit_type` | `varchar(20)` | NO | - |
| `auditor_id` | `bigint` | NO | FK -> `user_profiles` (CASCADE) |
| `audit_date` | `date` | NO | - |
| `status` | `varchar(20)` | NO | - |
| `findings` | `text` | NO | - |
| `created_at` | `datetime` | NO | - |
| `completed_at` | `datetime` | YES | - |

### 70. `notifications` (`Notification` — Operations, HR & Logs)
- **Primary Key:** `id`
- **Foreign Keys:** `recipient -> user_profiles(id) [on_delete=CASCADE]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_notifications_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `recipient_id` | `bigint` | NO | FK -> `user_profiles` (CASCADE) |
| `title` | `varchar(200)` | NO | - |
| `message` | `text` | NO | - |
| `notification_type` | `varchar(20)` | NO | - |
| `is_read` | `bool` | NO | - |
| `related_entity_type` | `varchar(50)` | NO | - |
| `related_entity_id` | `integer` | YES | - |
| `created_at` | `datetime` | NO | - |

### 71. `announcements` (`Announcement` — Operations, HR & Logs)
- **Primary Key:** `id`
- **Foreign Keys:** `created_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_announcements_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `title` | `varchar(200)` | NO | - |
| `content` | `text` | NO | - |
| `is_active` | `bool` | NO | - |
| `created_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `created_at` | `datetime` | NO | - |
| `posted_at` | `datetime` | YES | - |

### 72. `attendance_records` (`AttendanceRecord` — Operations, HR & Logs)
- **Primary Key:** `id`
- **Foreign Keys:** `employee -> employees(id) [on_delete=CASCADE]`, `branch -> branches(id) [on_delete=CASCADE]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `attendance_type` | `varchar(20)` | NO | - |
| `employee_id` | `bigint` | NO | FK -> `employees` (CASCADE) |
| `branch_id` | `bigint` | NO | FK -> `branches` (CASCADE) |
| `timestamp` | `datetime` | NO | - |
| `location` | `varchar(100)` | NO | - |
| `notes` | `varchar(200)` | NO | - |

### 73. `leave_requests` (`LeaveRequest` — Operations, HR & Logs)
- **Primary Key:** `id`
- **Foreign Keys:** `employee -> employees(id) [on_delete=CASCADE]`, `approved_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** `chk_leave_requests_end_gte_start`
- **Indexes:** `idx_leave_requests_status`, `idx_leave_requests_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `leave_id` | `varchar(50)` | NO | UNIQUE |
| `employee_id` | `bigint` | NO | FK -> `employees` (CASCADE) |
| `leave_type` | `varchar(20)` | NO | - |
| `start_date` | `date` | NO | - |
| `end_date` | `date` | NO | - |
| `reason` | `text` | NO | - |
| `status` | `varchar(20)` | NO | - |
| `approved_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `created_at` | `datetime` | NO | - |
| `approved_at` | `datetime` | YES | - |

### 74. `tags` (`Tag` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** None
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** `idx_tags_created_at`

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `name` | `varchar(50)` | NO | UNIQUE |
| `description` | `varchar(200)` | NO | - |
| `color` | `varchar(7)` | NO | - |
| `created_at` | `datetime` | NO | - |

### 75. `product_tags` (`ProductTag` — Inventory & Catalog)
- **Primary Key:** `id`
- **Foreign Keys:** `product -> products(id) [on_delete=CASCADE]`, `tag -> tags(id) [on_delete=CASCADE]`
- **Constraints:** `uq_product_tag_product_tag`
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `product_id` | `bigint` | NO | FK -> `products` (CASCADE) |
| `tag_id` | `bigint` | NO | FK -> `tags` (CASCADE) |

### 76. `system_settings` (`SystemSetting` — Operations, HR & Logs)
- **Primary Key:** `id`
- **Foreign Keys:** `updated_by -> user_profiles(id) [on_delete=SET_NULL]`
- **Constraints:** PK / UNIQUE / NOT NULL
- **Indexes:** PK / FK Auto-Indexes

| Column | Data Type | Nullable | Key / Notes |
|---|---|---|---|
| `id` | `integer` | NO | PK |
| `key` | `varchar(100)` | NO | UNIQUE |
| `value` | `text` | NO | - |
| `description` | `varchar(200)` | NO | - |
| `updated_by_id` | `bigint` | YES | FK -> `user_profiles` (SET_NULL) |
| `updated_at` | `datetime` | NO | - |


---

# R4: DQL Reporting Queries & Relational Algebra (Lecture #10)
**Course:** CNC 314 — Database Systems (E-JUST, Dr. Mohamed Issa)  
**Notation:** Selection ($\sigma$), Projection ($\pi$), Rename ($\rho$), Natural/Equi-Join ($\bowtie$), Left Outer Join ($\mathbin{\text{⟕}}$), Union ($\cup$), Grouping & Aggregation ($\mathcal{F}$)

---

## Q1 [INNER JOIN]: Fulfilled & Active Sales Orders with Customer & Product Breakdown
- **SQL (`sql/queries.sql`):**
  ```sql
  SELECT so.order_number, c.name AS customer_name, so.status, ROUND(so.total_amount, 2) AS total_amount,
         GROUP_CONCAT(DISTINCT p.name) AS products, SUM(sol.quantity) AS total_units
  FROM sales_orders so
  INNER JOIN customers c ON so.customer_id = c.id
  INNER JOIN sales_order_lines sol ON so.id = sol.sales_order_id
  INNER JOIN products p ON sol.product_id = p.id
  WHERE so.status IN ('shipped', 'delivered', 'confirmed')
  GROUP BY so.id, so.order_number, c.name, so.status, so.total_amount
  ORDER BY so.total_amount DESC;
  ```
- **Relational Algebra:**
  $$\text{so.id, so.order\_number, c.name, so.status, so.total\_amount} \;\mathcal{F}_{\text{SUM(sol.quantity)}}(\sigma_{\text{status} \in \{\text{'shipped','delivered','confirmed'}\}}(\text{sales\_orders} \bowtie_{\text{customer\_id=c.id}} \text{customers} \bowtie_{\text{so.id=sales\_order\_id}} \text{sales\_order\_lines} \bowtie_{\text{product\_id=p.id}} \text{products}))$$
- **Sample Output (`db.sqlite3`):** `7 rows` — e.g., `('SO-2026-0008', 'Nile Retail Partner 9', 'delivered', 10835.81, 'Steel-Toe Safety Boots,Variable Frequency Drive 15HP', 32)`

---

## Q2 [LEFT JOIN]: Complete Product Catalog with On-Hand Lot/Batch Stock
- **SQL (`sql/queries.sql`):**
  ```sql
  SELECT p.sku, p.name AS product_name, pc.name AS category_name, b.name AS brand_name,
         COALESCE(SUM(lb.quantity), 0) AS on_hand_qty, p.reorder_point
  FROM products p
  INNER JOIN product_categories pc ON p.category_id = pc.id
  LEFT JOIN brands b ON p.brand_id = b.id
  LEFT JOIN lots_batches lb ON p.id = lb.product_id AND lb.is_active = 1
  GROUP BY p.id, p.sku, p.name, pc.name, b.name, p.reorder_point
  ORDER BY on_hand_qty ASC;
  ```
- **Relational Algebra:**
  $$\text{p.id, p.sku, p.name, pc.name, b.name, p.reorder\_point} \;\mathcal{F}_{\text{SUM(lb.quantity)}}((\text{products} \bowtie \text{product\_categories}) \mathbin{\text{⟕}} \text{brands} \mathbin{\text{⟕}} \sigma_{\text{is\_active}=1}(\text{lots\_batches}))$$
- **Sample Output (`db.sqlite3`):** `10 rows` — e.g., `('SKU-1002', 'PLC Control Module X20', 'Electronics', 'Schneider', 22, 20)`

---

## Q3 [GROUP BY + HAVING]: Top B2B Customers with Total Order Value > 5,000
- **SQL (`sql/queries.sql`):**
  ```sql
  SELECT c.code AS customer_code, c.name AS customer_name, COUNT(so.id) AS order_count,
         ROUND(SUM(so.total_amount), 2) AS total_spend, ROUND(AVG(so.total_amount), 2) AS avg_order_value
  FROM customers c
  INNER JOIN sales_orders so ON c.id = so.customer_id
  GROUP BY c.id, c.code, c.name
  HAVING SUM(so.total_amount) > 5000
  ORDER BY total_spend DESC;
  ```
- **Relational Algebra:**
  $$\sigma_{\text{total\_spend} > 5000}\Big(\rho_{\text{(customer\_code, customer\_name, order\_count, total\_spend, avg\_order\_value)}}\big(_{\text{c.id, c.code, c.name}}\mathcal{F}_{\text{COUNT(so.id), SUM(so.total\_amount), AVG(so.total\_amount)}}(\text{customers} \bowtie_{\text{c.id=customer\_id}} \text{sales\_orders})\big)\Big)$$
- **Sample Output (`db.sqlite3`):** `5 rows` — e.g., `('CUST003', 'Nile Retail Partner 3', 1, 14365.45, 14365.45)`

---

## Q4 [COUNT / SUM / AVG / MIN / MAX]: Stock Movement Valuation & Unit Metrics by Type
- **SQL (`sql/queries.sql`):**
  ```sql
  SELECT sm.movement_type, COUNT(sml.id) AS line_count, SUM(sml.quantity) AS total_units_moved,
         ROUND(AVG(sml.unit_cost), 2) AS avg_unit_cost, ROUND(MIN(sml.unit_cost), 2) AS min_unit_cost,
         ROUND(MAX(sml.unit_cost), 2) AS max_unit_cost, ROUND(SUM(sml.total_value), 2) AS total_movement_value
  FROM stock_movements sm
  INNER JOIN stock_movement_lines sml ON sm.id = sml.movement_id
  GROUP BY sm.movement_type
  ORDER BY total_movement_value DESC;
  ```
- **Relational Algebra:**
  $$_{\text{sm.movement\_type}}\mathcal{F}_{\text{COUNT(sml.id), SUM(sml.quantity), AVG(sml.unit\_cost), MIN(sml.unit\_cost), MAX(sml.unit\_cost), SUM(sml.total\_value)}}(\text{stock\_movements} \bowtie_{\text{sm.id=movement\_id}} \text{stock\_movement\_lines})$$
- **Sample Output (`db.sqlite3`):** `2 rows` — e.g., `('inbound', 10, 409, 124.01, 26.62, 241.98, 59607.56)`

---

## Q5 [EXISTS]: Suppliers with Active Purchase Orders
- **SQL (`sql/queries.sql`):**
  ```sql
  SELECT sup.code AS supplier_code, sup.name AS supplier_name, sup.contact_person, sup.payment_terms
  FROM suppliers sup
  WHERE EXISTS (
      SELECT 1 FROM purchase_orders po
      WHERE po.supplier_id = sup.id AND po.status IN ('submitted', 'approved', 'partially_received', 'received')
  )
  ORDER BY sup.name;
  ```
- **Relational Algebra (Semi-Join equivalent of EXISTS):**
  $$\pi_{\text{sup.code, sup.name, sup.contact\_person, sup.payment\_terms}}\big(\text{suppliers} \ltimes_{\text{sup.id=po.supplier\_id}} \sigma_{\text{status} \in \{\text{'submitted','approved','partially\_received','received'}\}}(\text{purchase\_orders})\big)$$
- **Sample Output (`db.sqlite3`):** `8 rows` — e.g., `('SUP002', 'Mediterranean Supply Co 2', 'Eng. Karim 2', 'Net 30')`

---

## Q6 [IN]: Products in Priority Industrial & Electronics Categories
- **SQL (`sql/queries.sql`):**
  ```sql
  SELECT p.sku, p.name AS product_name, pc.name AS category_name, p.weight_per_unit, p.reorder_point
  FROM products p
  INNER JOIN product_categories pc ON p.category_id = pc.id
  WHERE pc.name IN ('Electronics', 'Industrial Motors', 'Cold Chain')
  ORDER BY pc.name, p.sku;
  ```
- **Relational Algebra:**
  $$\pi_{\text{p.sku, p.name, pc.name, p.weight\_per\_unit, p.reorder\_point}}\big(\sigma_{\text{pc.name} \in \{\text{'Electronics','Industrial Motors','Cold Chain'}\}}(\text{products} \bowtie_{\text{category\_id=pc.id}} \text{product\_categories})\big)$$
- **Sample Output (`db.sqlite3`):** `6 rows` — e.g., `('SKU-1004', 'Thermal Pallet Sensor', 'Cold Chain', 0.4, 30)`

---

## Q7 [BETWEEN]: Invoices Issued Within Value Band (1,000 to 50,000)
- **SQL (`sql/queries.sql`):**
  ```sql
  SELECT inv.invoice_id, inv.invoice_type, inv.status, inv.issue_date, inv.due_date, ROUND(inv.total_amount, 2) AS total_amount
  FROM invoices inv
  WHERE inv.total_amount BETWEEN 1000 AND 50000
  ORDER BY inv.issue_date DESC;
  ```
- **Relational Algebra:**
  $$\pi_{\text{invoice\_id, invoice\_type, status, issue\_date, due\_date, total\_amount}}\big(\sigma_{1000 \le \text{total\_amount} \le 50000}(\text{invoices})\big)$$
- **Sample Output (`db.sqlite3`):** `6 rows` — e.g., `('INV-2026-0006', 'sales', 'sent', '2026-12-06', '2027-01-05', 4628.73)`

---

## Q8 [LIKE]: Storage Locations Matching Receiving/Bulk Zone Code Patterns
- **SQL (`sql/queries.sql`):**
  ```sql
  SELECT sl.code AS location_code, wz.name AS zone_name, b.name AS branch_name, sh.capacity_units
  FROM storage_locations sl
  INNER JOIN warehouse_zones wz ON sl.zone_id = wz.id
  INNER JOIN branches b ON wz.branch_id = b.id
  INNER JOIN shelves sh ON sl.shelf_id = sh.id
  WHERE sl.code LIKE '%-Z%' AND wz.name LIKE '%Zone%'
  ORDER BY sl.code;
  ```
- **Relational Algebra:**
  $$\pi_{\text{sl.code, wz.name, b.name, sh.capacity\_units}}\big(\sigma_{\text{pattern(sl.code, '\%-Z\%')} \land \text{pattern(wz.name, '\%Zone\%')}}(\text{storage\_locations} \bowtie \text{warehouse\_zones} \bowtie \text{branches} \bowtie \text{shelves})\big)$$
- **Sample Output (`db.sqlite3`):** `9 rows` — e.g., `('ACME0101-Z11-A1-R1-S1', 'Receiving Zone', 'Acme Logistics Branch 1', 200)`

---

## Q9 [UNION]: Unified Inbound (PO) & Outbound (SO) Order Activity Ledger
- **SQL (`sql/queries.sql`):**
  ```sql
  SELECT 'INBOUND_PO' AS direction, po.po_number AS doc_number, sup.name AS counterparty, po.status, po.order_date, ROUND(po.total_amount, 2) AS total_amount
  FROM purchase_orders po INNER JOIN suppliers sup ON po.supplier_id = sup.id
  UNION
  SELECT 'OUTBOUND_SO' AS direction, so.order_number AS doc_number, c.name AS counterparty, so.status, so.order_date, ROUND(so.total_amount, 2) AS total_amount
  FROM sales_orders so INNER JOIN customers c ON so.customer_id = c.id
  ORDER BY order_date DESC, doc_number;
  ```
- **Relational Algebra:**
  $$\pi_{\text{'INBOUND\_PO', po\_number, sup.name, status, order\_date, total\_amount}}(\text{purchase\_orders} \bowtie \text{suppliers}) \;\cup\; \pi_{\text{'OUTBOUND\_SO', order\_number, c.name, status, order\_date, total\_amount}}(\text{sales\_orders} \bowtie \text{customers})$$
- **Sample Output (`db.sqlite3`):** `16 rows` — e.g., `('OUTBOUND_SO', 'SO-2026-0008', 'Nile Retail Partner 9', 'delivered', '2026-12-08', 10835.81)`

---

## Q10 [CORRELATED SUBQUERY]: Storage Locations with Cycle Count & Unit Throughput
- **SQL (`sql/queries.sql`):**
  ```sql
  SELECT sl.code AS location_code, wz.name AS zone_name,
         (SELECT COUNT(*) FROM inventory_count_lines icl WHERE icl.storage_location_id = sl.id) AS cycle_count_records,
         (SELECT COALESCE(SUM(sml.quantity), 0) FROM stock_movement_lines sml WHERE sml.storage_location_id = sl.id) AS total_units_handled
  FROM storage_locations sl
  INNER JOIN warehouse_zones wz ON sl.zone_id = wz.id
  ORDER BY total_units_handled DESC, sl.code;
  ```
- **Relational Algebra:**
  $$\pi_{\text{sl.code, wz.name, cycle\_count\_records, total\_units\_handled}}\big((\text{storage\_locations} \bowtie \text{warehouse\_zones}) \mathbin{\text{⟕}} (_{\text{storage\_location\_id}}\mathcal{F}_{\text{COUNT(*)}}(\text{inventory\_count\_lines})) \mathbin{\text{⟕}} (_{\text{storage\_location\_id}}\mathcal{F}_{\text{SUM(quantity)}}(\text{stock\_movement\_lines}))\big)$$
- **Sample Output (`db.sqlite3`):** `9 rows` — e.g., `('BETA0201-Z31-A1-R1-S1', 'Receiving Zone', 0, 118)`

---

## Q11 [SET DIFFERENCE / EXCEPT]: Catalog Products Never Included in Any Sales Order
- **SQL (`sql/queries.sql`):**
  ```sql
  SELECT p.id AS product_id, p.sku, p.name AS product_name
  FROM products p
  EXCEPT
  SELECT p.id AS product_id, p.sku, p.name AS product_name
  FROM products p
  INNER JOIN sales_order_lines sol ON p.id = sol.product_id
  ORDER BY sku;
  ```
- **Relational Algebra:**
  $$\pi_{\text{id, sku, name}}(\text{products}) \;-\; \pi_{\text{p.id, p.sku, p.name}}(\text{products} \bowtie_{\text{p.id=sol.product\_id}} \text{sales\_order\_lines})$$
- **Sample Output (`db.sqlite3`):** `1 row` — `(1, 'SKU-1001', 'Industrial Servo Motor 5kW')`

---

## Q12 [RELATIONAL DIVISION / Double NOT EXISTS]: Branches Containing All Distinct Zone Types
- **SQL (`sql/queries.sql`):**
  ```sql
  SELECT b.code AS branch_code, b.name AS branch_name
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
  ```
- **Relational Algebra:**
  $$\rho_{\text{(branch\_id, zone\_name)}}\big(\pi_{\text{branch\_id, name}}(\text{warehouse\_zones})\big) \;\div\; \rho_{\text{(zone\_name)}}\big(\pi_{\text{name}}(\text{warehouse\_zones})\big) \;\bowtie\; \pi_{\text{id, code, name}}(\text{branches})$$
- **Sample Output (`db.sqlite3`):** `3 rows` — e.g., `('ACME0101', 'Acme Logistics Branch 1')`

