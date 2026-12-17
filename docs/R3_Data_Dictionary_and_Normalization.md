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
