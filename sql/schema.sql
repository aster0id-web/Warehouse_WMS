-- Enterprise WMS Physical Schema (Exported 1:1 from db.sqlite3)
-- Includes all 76 tables, CHECK constraints, UNIQUE constraints, and 99+ indexes

CREATE TABLE "adjustment_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "old_quantity" integer NOT NULL, "new_quantity" integer NOT NULL, "reason_detail" varchar(200) NOT NULL, "unit_cost" decimal NULL, "adjustment_id" bigint NOT NULL REFERENCES "inventory_adjustments" ("id") DEFERRABLE INITIALLY DEFERRED, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "storage_location_id" bigint NOT NULL REFERENCES "storage_locations" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_adjustment_lines_old_quantity_gte0" CHECK ("old_quantity" >= 0), CONSTRAINT "chk_adjustment_lines_new_quantity_gte0" CHECK ("new_quantity" >= 0), CONSTRAINT "chk_adjustment_lines_unit_cost_gte0" CHECK (("unit_cost" IS NULL OR "unit_cost" >= '0')));

CREATE TABLE "aisles" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "code" varchar(20) NOT NULL, "length_m" decimal NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "zone_id" bigint NOT NULL REFERENCES "warehouse_zones" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_aisles_length_m_gt0" CHECK ("length_m" > '0'));

CREATE TABLE "announcements" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "title" varchar(200) NOT NULL, "content" text NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "posted_at" datetime NULL, "created_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "announcements_target_audience" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "announcement_id" bigint NOT NULL REFERENCES "announcements" ("id") DEFERRABLE INITIALLY DEFERRED, "userprofile_id" bigint NOT NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "attendance_records" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "attendance_type" varchar(20) NOT NULL, "timestamp" datetime NOT NULL, "location" varchar(100) NOT NULL, "notes" varchar(200) NOT NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "employee_id" bigint NOT NULL REFERENCES "employees" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "audits" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "audit_id" varchar(50) NOT NULL UNIQUE, "audit_type" varchar(20) NOT NULL, "audit_date" date NOT NULL, "status" varchar(20) NOT NULL, "findings" text NOT NULL, "created_at" datetime NOT NULL, "completed_at" datetime NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "auditor_id" bigint NOT NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "branches" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL, "code" varchar(20) NOT NULL, "address" text NOT NULL, "phone" varchar(30) NOT NULL, "email" varchar(100) NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "company_id" bigint NOT NULL REFERENCES "companies" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "brands" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL UNIQUE, "code" varchar(20) NOT NULL UNIQUE, "country_of_origin" varchar(100) NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL);

CREATE TABLE "companies" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL UNIQUE, "code" varchar(20) NOT NULL UNIQUE, "description" varchar(500) NOT NULL, "address" text NOT NULL, "phone" varchar(30) NOT NULL, "email" varchar(100) NOT NULL, "website" varchar(200) NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL);

CREATE TABLE "customer_complaints" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "complaint_id" varchar(50) NOT NULL UNIQUE, "complaint_type" varchar(50) NOT NULL, "status" varchar(20) NOT NULL, "description" text NOT NULL, "resolved_at" datetime NULL, "created_at" datetime NOT NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "customer_id" bigint NOT NULL REFERENCES "customers" ("id") DEFERRABLE INITIALLY DEFERRED, "product_id" bigint NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "resolved_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "customers" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL UNIQUE, "code" varchar(20) NOT NULL UNIQUE, "description" varchar(500) NOT NULL, "address" text NOT NULL, "phone" varchar(30) NOT NULL, "email" varchar(100) NOT NULL, "tax_id" varchar(50) NOT NULL UNIQUE, "credit_limit" decimal NOT NULL, "payment_terms" varchar(50) NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, CONSTRAINT "chk_customers_credit_limit_gte0" CHECK ("credit_limit" >= '0'));

CREATE TABLE "damage_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "quantity_damaged" integer NOT NULL, "cause_detail" varchar(200) NOT NULL, "notes" varchar(200) NOT NULL, "damage_report_id" bigint NOT NULL REFERENCES "damage_reports" ("id") DEFERRABLE INITIALLY DEFERRED, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "storage_location_id" bigint NULL REFERENCES "storage_locations" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_damage_lines_quantity_damaged_gte0" CHECK ("quantity_damaged" >= 0));

CREATE TABLE "damage_reports" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "damage_id" varchar(50) NOT NULL UNIQUE, "reported_at" datetime NOT NULL, "status" varchar(20) NOT NULL, "cause" varchar(200) NOT NULL, "notes" text NOT NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "reported_by_id" bigint NOT NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "delivery_note_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "quantity_delivered" integer NOT NULL, "quantity_ordered" integer NOT NULL, "notes" varchar(200) NOT NULL, "delivery_note_id" bigint NOT NULL REFERENCES "delivery_notes" ("id") DEFERRABLE INITIALLY DEFERRED, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_delivery_note_lines_quantity_delivered_gte0" CHECK ("quantity_delivered" >= 0), CONSTRAINT "chk_delivery_note_lines_quantity_ordered_gte0" CHECK ("quantity_ordered" >= 0));

CREATE TABLE "delivery_notes" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "delivery_note_id" varchar(50) NOT NULL UNIQUE, "delivery_date" datetime NOT NULL, "status" varchar(20) NOT NULL, "notes" text NOT NULL, "created_at" datetime NOT NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "sales_order_id" bigint NOT NULL REFERENCES "sales_orders" ("id") DEFERRABLE INITIALLY DEFERRED, "delivered_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "departments" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL, "code" varchar(20) NOT NULL, "description" varchar(500) NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "head_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "driver_assignments" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "assigned_at" datetime NOT NULL, "status" varchar(20) NOT NULL, "employee_id" bigint NOT NULL REFERENCES "employees" ("id") DEFERRABLE INITIALLY DEFERRED, "trip_id" bigint NOT NULL REFERENCES "trips" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "uq_driver_assignment_emp_trip" UNIQUE ("employee_id", "trip_id"));

CREATE TABLE "employee_schedules" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "date" date NOT NULL, "is_working" bool NOT NULL, "created_at" datetime NOT NULL, "employee_id" bigint NOT NULL REFERENCES "employees" ("id") DEFERRABLE INITIALLY DEFERRED, "shift_id" bigint NOT NULL REFERENCES "shifts" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "uq_employee_schedule_emp_shift_date" UNIQUE ("employee_id", "shift_id", "date"));

CREATE TABLE "employees" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "position" varchar(100) NOT NULL, "employment_type" varchar(20) NOT NULL, "hire_date" date NOT NULL, "termination_date" date NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "department_id" bigint NULL REFERENCES "departments" ("id") DEFERRABLE INITIALLY DEFERRED, "user_profile_id" bigint NOT NULL UNIQUE REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "fuel_records" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "liters" decimal NOT NULL, "cost" decimal NOT NULL, "price_per_liter" decimal NOT NULL, "date_recorded" datetime NOT NULL, "station_name" varchar(100) NOT NULL, "location" varchar(200) NOT NULL, "trip_id" bigint NOT NULL REFERENCES "trips" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_fuel_records_cost_gte0" CHECK ("cost" >= '0'), CONSTRAINT "chk_fuel_records_price_per_liter_gte0" CHECK ("price_per_liter" >= '0'));

CREATE TABLE "inspection_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "test_result" varchar(100) NOT NULL, "passed" bool NOT NULL, "notes" varchar(200) NOT NULL, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "inspection_id" bigint NOT NULL REFERENCES "quality_inspections" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "inventory_adjustments" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "adjustment_id" varchar(50) NOT NULL UNIQUE, "adjustment_type" varchar(30) NOT NULL, "reason" varchar(200) NOT NULL, "status" varchar(20) NOT NULL, "created_at" datetime NOT NULL, "approved_at" datetime NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "adjusted_by_id" bigint NOT NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED, "approved_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "inventory_count_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "expected_quantity" integer NOT NULL, "actual_quantity" integer NOT NULL, "variance" integer NULL, "variance_percentage" decimal NULL, "notes" varchar(200) NOT NULL, "count_id" bigint NOT NULL REFERENCES "inventory_counts" ("id") DEFERRABLE INITIALLY DEFERRED, "storage_location_id" bigint NOT NULL REFERENCES "storage_locations" ("id") DEFERRABLE INITIALLY DEFERRED, "checked_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_inventory_count_lines_expected_quantity_gte0" CHECK ("expected_quantity" >= 0), CONSTRAINT "chk_inventory_count_lines_actual_quantity_gte0" CHECK ("actual_quantity" >= 0));

CREATE TABLE "inventory_counts" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL, "count_date" date NOT NULL, "status" varchar(20) NOT NULL, "notes" text NOT NULL, "created_at" datetime NOT NULL, "completed_at" datetime NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "zone_id" bigint NULL REFERENCES "warehouse_zones" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "invoice_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "description" varchar(200) NOT NULL, "quantity" integer NOT NULL, "unit_price" decimal NOT NULL, "total_price" decimal NOT NULL, "invoice_id" bigint NOT NULL REFERENCES "invoices" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_invoice_lines_quantity_gte0" CHECK ("quantity" >= 0), CONSTRAINT "chk_invoice_lines_unit_price_gte0" CHECK ("unit_price" >= '0'), CONSTRAINT "chk_invoice_lines_total_price_gte0" CHECK ("total_price" >= '0'));

CREATE TABLE "invoices" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "invoice_id" varchar(50) NOT NULL UNIQUE, "invoice_type" varchar(20) NOT NULL, "issue_date" date NOT NULL, "due_date" date NOT NULL, "total_amount" decimal NOT NULL, "tax_amount" decimal NOT NULL, "status" varchar(20) NOT NULL, "created_at" datetime NOT NULL, "paid_at" datetime NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "purchase_order_id" bigint NULL REFERENCES "purchase_orders" ("id") DEFERRABLE INITIALLY DEFERRED, "sales_order_id" bigint NULL REFERENCES "sales_orders" ("id") DEFERRABLE INITIALLY DEFERRED, "created_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED, "tax_rate_id" bigint NULL REFERENCES "tax_rates" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_invoices_total_amount_gte0" CHECK ("total_amount" >= '0'), CONSTRAINT "chk_invoices_tax_amount_gte0" CHECK ("tax_amount" >= '0'), CONSTRAINT "chk_invoices_due_gte_issue" CHECK ("due_date" >= ("issue_date")));

CREATE TABLE "leave_requests" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "leave_id" varchar(50) NOT NULL UNIQUE, "leave_type" varchar(20) NOT NULL, "start_date" date NOT NULL, "end_date" date NOT NULL, "reason" text NOT NULL, "status" varchar(20) NOT NULL, "created_at" datetime NOT NULL, "approved_at" datetime NULL, "employee_id" bigint NOT NULL REFERENCES "employees" ("id") DEFERRABLE INITIALLY DEFERRED, "approved_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_leave_requests_end_gte_start" CHECK ("end_date" >= ("start_date")));

CREATE TABLE "loading_task_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "quantity_to_load" integer NOT NULL, "quantity_loaded" integer NOT NULL, "notes" varchar(200) NOT NULL, "loading_task_id" bigint NOT NULL REFERENCES "loading_tasks" ("id") DEFERRABLE INITIALLY DEFERRED, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "storage_location_id" bigint NULL REFERENCES "storage_locations" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_loading_task_lines_quantity_to_load_gte0" CHECK ("quantity_to_load" >= 0), CONSTRAINT "chk_loading_task_lines_quantity_loaded_gte0" CHECK ("quantity_loaded" >= 0));

CREATE TABLE "loading_tasks" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "task_id" varchar(50) NOT NULL UNIQUE, "status" varchar(20) NOT NULL, "started_at" datetime NULL, "completed_at" datetime NULL, "created_at" datetime NOT NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "shipment_id" bigint NOT NULL REFERENCES "shipments" ("id") DEFERRABLE INITIALLY DEFERRED, "created_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "lots_batches" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "lot_number" varchar(50) NOT NULL, "batch_number" varchar(50) NOT NULL, "production_date" date NOT NULL, "expiration_date" date NULL, "quantity" integer NOT NULL, "country_of_origin" varchar(100) NOT NULL, "received_date" date NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_lots_batches_quantity_gte0" CHECK ("quantity" >= 0));

CREATE TABLE "maintenance_jobs" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "description" varchar(500) NOT NULL, "job_type" varchar(50) NOT NULL, "scheduled_date" date NOT NULL, "completed_date" date NULL, "cost" decimal NULL, "mileage_at_service" integer NULL, "mechanic" varchar(100) NOT NULL, "is_completed" bool NOT NULL, "created_at" datetime NOT NULL, "vehicle_id" bigint NOT NULL REFERENCES "vehicles" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_maintenance_jobs_cost_gte0" CHECK (("cost" IS NULL OR "cost" >= '0')));

CREATE TABLE "notifications" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "title" varchar(200) NOT NULL, "message" text NOT NULL, "notification_type" varchar(20) NOT NULL, "is_read" bool NOT NULL, "related_entity_type" varchar(50) NOT NULL, "related_entity_id" integer NULL, "created_at" datetime NOT NULL, "recipient_id" bigint NOT NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "packing_task_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "quantity_to_pack" integer NOT NULL, "quantity_packed" integer NOT NULL, "notes" varchar(200) NOT NULL, "packing_task_id" bigint NOT NULL REFERENCES "packing_tasks" ("id") DEFERRABLE INITIALLY DEFERRED, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "storage_location_id" bigint NULL REFERENCES "storage_locations" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_packing_task_lines_quantity_to_pack_gte0" CHECK ("quantity_to_pack" >= 0), CONSTRAINT "chk_packing_task_lines_quantity_packed_gte0" CHECK ("quantity_packed" >= 0));

CREATE TABLE "packing_tasks" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "task_id" varchar(50) NOT NULL UNIQUE, "status" varchar(20) NOT NULL, "started_at" datetime NULL, "completed_at" datetime NULL, "created_at" datetime NOT NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "shipment_id" bigint NOT NULL REFERENCES "shipments" ("id") DEFERRABLE INITIALLY DEFERRED, "created_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "payments" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "payment_id" varchar(50) NOT NULL UNIQUE, "amount" decimal NOT NULL, "payment_method" varchar(20) NOT NULL, "transaction_id" varchar(100) NOT NULL UNIQUE, "payment_date" datetime NOT NULL, "created_at" datetime NOT NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "invoice_id" bigint NOT NULL REFERENCES "invoices" ("id") DEFERRABLE INITIALLY DEFERRED, "recorded_by_id" bigint NOT NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_payments_amount_gte0" CHECK ("amount" >= '0'));

CREATE TABLE "permissions" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL UNIQUE, "codename" varchar(50) NOT NULL UNIQUE, "description" varchar(200) NOT NULL, "content_type" varchar(100) NOT NULL);

CREATE TABLE "picking_task_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "quantity_to_pick" integer NOT NULL, "quantity_picked" integer NOT NULL, "notes" varchar(200) NOT NULL, "picking_task_id" bigint NOT NULL REFERENCES "picking_tasks" ("id") DEFERRABLE INITIALLY DEFERRED, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "storage_location_id" bigint NULL REFERENCES "storage_locations" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_picking_task_lines_quantity_to_pick_gte0" CHECK ("quantity_to_pick" >= 0), CONSTRAINT "chk_picking_task_lines_quantity_picked_gte0" CHECK ("quantity_picked" >= 0));

CREATE TABLE "picking_tasks" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "task_id" varchar(50) NOT NULL UNIQUE, "status" varchar(20) NOT NULL, "priority" varchar(10) NOT NULL, "started_at" datetime NULL, "completed_at" datetime NULL, "created_at" datetime NOT NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "sales_order_id" bigint NOT NULL REFERENCES "sales_orders" ("id") DEFERRABLE INITIALLY DEFERRED, "created_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "product_categories" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL UNIQUE, "code" varchar(20) NOT NULL UNIQUE, "description" varchar(500) NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "parent_id" bigint NULL REFERENCES "product_categories" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "product_tags" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "tag_id" bigint NOT NULL REFERENCES "tags" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "uq_product_tag_product_tag" UNIQUE ("product_id", "tag_id"));

CREATE TABLE "product_variants" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL, "sku_suffix" varchar(20) NOT NULL UNIQUE, "attributes" text NOT NULL CHECK ((JSON_VALID("attributes") OR "attributes" IS NULL)), "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "product_id" bigint NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "products" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "sku" varchar(50) NOT NULL UNIQUE, "name" varchar(200) NOT NULL, "description" text NOT NULL, "unit_of_measure" varchar(20) NOT NULL, "weight_per_unit" decimal NULL, "reorder_point" integer NOT NULL, "max_stock_level" integer NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "brand_id" bigint NULL REFERENCES "brands" ("id") DEFERRABLE INITIALLY DEFERRED, "category_id" bigint NOT NULL REFERENCES "product_categories" ("id") DEFERRABLE INITIALLY DEFERRED, "height_cm" decimal NULL, "length_cm" decimal NULL, "width_cm" decimal NULL, CONSTRAINT "chk_products_weight_per_unit_gt0" CHECK (("weight_per_unit" IS NULL OR "weight_per_unit" > '0')), CONSTRAINT "chk_products_reorder_point_gte0" CHECK ("reorder_point" >= 0), CONSTRAINT "chk_products_max_stock_level_gte0" CHECK ("max_stock_level" >= 0), CONSTRAINT "chk_products_length_cm_gte0" CHECK (("length_cm" IS NULL OR "length_cm" >= '0')), CONSTRAINT "chk_products_width_cm_gte0" CHECK (("width_cm" IS NULL OR "width_cm" >= '0')), CONSTRAINT "chk_products_height_cm_gte0" CHECK (("height_cm" IS NULL OR "height_cm" >= '0')), CONSTRAINT "chk_products_max_gte_reorder" CHECK ("max_stock_level" >= ("reorder_point")));

CREATE TABLE "purchase_order_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "quantity_ordered" integer NOT NULL, "quantity_received" integer NOT NULL, "unit_price" decimal NOT NULL, "total_price" decimal NOT NULL, "expected_date" date NULL, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "purchase_order_id" bigint NOT NULL REFERENCES "purchase_orders" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_purchase_order_lines_quantity_ordered_gte0" CHECK ("quantity_ordered" >= 0), CONSTRAINT "chk_purchase_order_lines_quantity_received_gte0" CHECK ("quantity_received" >= 0), CONSTRAINT "chk_purchase_order_lines_unit_price_gte0" CHECK ("unit_price" >= '0'), CONSTRAINT "chk_purchase_order_lines_total_price_gte0" CHECK ("total_price" >= '0'));

CREATE TABLE "purchase_orders" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "po_number" varchar(50) NOT NULL UNIQUE, "status" varchar(20) NOT NULL, "order_date" date NOT NULL, "expected_delivery" date NULL, "delivered_date" date NULL, "total_amount" decimal NOT NULL, "tax_amount" decimal NOT NULL, "notes" text NOT NULL, "created_at" datetime NOT NULL, "approved_at" datetime NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "supplier_id" bigint NOT NULL REFERENCES "suppliers" ("id") DEFERRABLE INITIALLY DEFERRED, "created_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_purchase_orders_total_amount_gte0" CHECK ("total_amount" >= '0'), CONSTRAINT "chk_purchase_orders_tax_amount_gte0" CHECK ("tax_amount" >= '0'));

CREATE TABLE "quality_inspections" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "inspection_id" varchar(50) NOT NULL UNIQUE, "inspection_type" varchar(20) NOT NULL, "related_entity_type" varchar(50) NOT NULL, "related_entity_id" integer NULL, "inspection_date" datetime NOT NULL, "passed" bool NOT NULL, "notes" text NOT NULL, "rework_required" bool NOT NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "inspected_by_id" bigint NOT NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "racks" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "level" integer NOT NULL, "position" varchar(20) NOT NULL, "capacity_pallets" integer NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "aisle_id" bigint NOT NULL REFERENCES "aisles" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_racks_level_gt0" CHECK ("level" > 0), CONSTRAINT "chk_racks_capacity_pallets_gt0" CHECK ("capacity_pallets" > 0));

CREATE TABLE "replenishment_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "quantity" integer NOT NULL, "reason" varchar(200) NOT NULL, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "replenishment_id" bigint NOT NULL REFERENCES "replenishments" ("id") DEFERRABLE INITIALLY DEFERRED, "storage_location_id" bigint NOT NULL REFERENCES "storage_locations" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_replenishment_lines_quantity_gte0" CHECK ("quantity" >= 0));

CREATE TABLE "replenishments" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "replenishment_id" varchar(50) NOT NULL UNIQUE, "replenishment_type" varchar(20) NOT NULL, "status" varchar(20) NOT NULL, "created_at" datetime NOT NULL, "completed_at" datetime NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "created_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "reservation_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "quantity_reserved" integer NOT NULL, "quantity_allocated" integer NOT NULL, "order_ref" varchar(100) NOT NULL, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "reservation_id" bigint NOT NULL REFERENCES "reservations" ("id") DEFERRABLE INITIALLY DEFERRED, "storage_location_id" bigint NOT NULL REFERENCES "storage_locations" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_reservation_lines_quantity_reserved_gte0" CHECK ("quantity_reserved" >= 0), CONSTRAINT "chk_reservation_lines_quantity_allocated_gte0" CHECK ("quantity_allocated" >= 0));

CREATE TABLE "reservations" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "reservation_id" varchar(50) NOT NULL UNIQUE, "created_at" datetime NOT NULL, "confirmed_at" datetime NULL, "cancelled_at" datetime NULL, "created_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "return_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "quantity_returned" integer NOT NULL, "quantity_accepted" integer NOT NULL, "quantity_rejected" integer NOT NULL, "reason" varchar(200) NOT NULL, "notes" varchar(200) NOT NULL, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "return_request_id" bigint NOT NULL REFERENCES "return_requests" ("id") DEFERRABLE INITIALLY DEFERRED, "storage_location_id" bigint NULL REFERENCES "storage_locations" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_return_lines_quantity_returned_gte0" CHECK ("quantity_returned" >= 0), CONSTRAINT "chk_return_lines_quantity_accepted_gte0" CHECK ("quantity_accepted" >= 0), CONSTRAINT "chk_return_lines_quantity_rejected_gte0" CHECK ("quantity_rejected" >= 0));

CREATE TABLE "return_requests" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "return_id" varchar(50) NOT NULL UNIQUE, "status" varchar(20) NOT NULL, "return_reason" varchar(200) NOT NULL, "return_date" date NOT NULL, "created_at" datetime NOT NULL, "completed_at" datetime NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "customer_id" bigint NOT NULL REFERENCES "customers" ("id") DEFERRABLE INITIALLY DEFERRED, "sales_order_id" bigint NULL REFERENCES "sales_orders" ("id") DEFERRABLE INITIALLY DEFERRED, "processed_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "roles" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(50) NOT NULL UNIQUE, "description" varchar(200) NOT NULL, "created_at" datetime NOT NULL);

CREATE TABLE "roles_permissions" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "role_id" bigint NOT NULL REFERENCES "roles" ("id") DEFERRABLE INITIALLY DEFERRED, "permission_id" bigint NOT NULL REFERENCES "permissions" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "route_stops" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "stop_name" varchar(100) NOT NULL, "address" text NOT NULL, "sequence" integer NOT NULL, "is_required" bool NOT NULL, "created_at" datetime NOT NULL, "route_id" bigint NOT NULL REFERENCES "routes" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_route_stops_sequence_gt0" CHECK ("sequence" > 0));

CREATE TABLE "routes" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL UNIQUE, "description" varchar(500) NOT NULL, "distance_km" decimal NOT NULL, "estimated_duration_min" integer NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "destination_branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "origin_branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_routes_distance_km_gt0" CHECK ("distance_km" > '0'), CONSTRAINT "chk_routes_estimated_duration_min_gt0" CHECK ("estimated_duration_min" > 0));

CREATE TABLE "sales_order_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "quantity" integer NOT NULL, "unit_price" decimal NOT NULL, "total_price" decimal NOT NULL, "notes" varchar(200) NOT NULL, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "sales_order_id" bigint NOT NULL REFERENCES "sales_orders" ("id") DEFERRABLE INITIALLY DEFERRED, "warehouse_location_id" bigint NULL REFERENCES "storage_locations" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_sales_order_lines_quantity_gte0" CHECK ("quantity" >= 0), CONSTRAINT "chk_sales_order_lines_unit_price_gte0" CHECK ("unit_price" >= '0'), CONSTRAINT "chk_sales_order_lines_total_price_gte0" CHECK ("total_price" >= '0'));

CREATE TABLE "sales_orders" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "order_number" varchar(50) NOT NULL UNIQUE, "status" varchar(20) NOT NULL, "order_date" date NOT NULL, "expected_delivery" date NULL, "delivered_date" datetime NULL, "subtotal" decimal NOT NULL, "tax_amount" decimal NOT NULL, "total_amount" decimal NOT NULL, "discount_percent" decimal NOT NULL, "payment_term" varchar(30) NOT NULL, "notes" text NOT NULL, "created_at" datetime NOT NULL, "delivered_at" datetime NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "customer_id" bigint NOT NULL REFERENCES "customers" ("id") DEFERRABLE INITIALLY DEFERRED, "created_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_sales_orders_subtotal_gte0" CHECK ("subtotal" >= '0'), CONSTRAINT "chk_sales_orders_tax_amount_gte0" CHECK ("tax_amount" >= '0'), CONSTRAINT "chk_sales_orders_total_amount_gte0" CHECK ("total_amount" >= '0'), CONSTRAINT "chk_sales_orders_discount_percent_gte0" CHECK ("discount_percent" >= '0'), CONSTRAINT "chk_sales_orders_discount_pct_lte100" CHECK ("discount_percent" <= '100'));

CREATE TABLE "shelves" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "level" integer NOT NULL, "position" varchar(20) NOT NULL, "capacity_units" integer NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "rack_id" bigint NOT NULL REFERENCES "racks" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_shelves_level_gt0" CHECK ("level" > 0), CONSTRAINT "chk_shelves_capacity_units_gt0" CHECK ("capacity_units" > 0));

CREATE TABLE "shifts" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(50) NOT NULL UNIQUE, "start_time" time NOT NULL, "end_time" time NOT NULL, "description" varchar(200) NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL);

CREATE TABLE "shipment_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "quantity" integer NOT NULL, "unit" varchar(20) NOT NULL, "notes" varchar(200) NOT NULL, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "shipment_id" bigint NOT NULL REFERENCES "shipments" ("id") DEFERRABLE INITIALLY DEFERRED, "warehouse_location_id" bigint NULL REFERENCES "storage_locations" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_shipment_lines_quantity_gte0" CHECK ("quantity" >= 0));

CREATE TABLE "shipments" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "shipment_id" varchar(50) NOT NULL UNIQUE, "shipment_type" varchar(20) NOT NULL, "status" varchar(20) NOT NULL, "scheduled_departure" datetime NULL, "actual_departure" datetime NULL, "scheduled_arrival" datetime NULL, "actual_arrival" datetime NULL, "total_weight" decimal NULL, "total_volume" decimal NULL, "notes" text NOT NULL, "created_at" datetime NOT NULL, "delivered_at" datetime NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "customer_id" bigint NOT NULL REFERENCES "customers" ("id") DEFERRABLE INITIALLY DEFERRED, "route_id" bigint NULL REFERENCES "routes" ("id") DEFERRABLE INITIALLY DEFERRED, "vehicle_id" bigint NULL REFERENCES "vehicles" ("id") DEFERRABLE INITIALLY DEFERRED, "created_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_shipments_total_weight_gt0" CHECK (("total_weight" IS NULL OR "total_weight" > '0')), CONSTRAINT "chk_shipments_total_volume_gt0" CHECK (("total_volume" IS NULL OR "total_volume" > '0')));

CREATE TABLE "stock_movement_lines" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "quantity" integer NOT NULL, "previous_quantity" integer NOT NULL, "new_quantity" integer NOT NULL, "unit_cost" decimal NULL, "total_value" decimal NULL, "movement_id" bigint NOT NULL REFERENCES "stock_movements" ("id") DEFERRABLE INITIALLY DEFERRED, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, "storage_location_id" bigint NOT NULL REFERENCES "storage_locations" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_stock_movement_lines_quantity_gte0" CHECK ("quantity" >= 0), CONSTRAINT "chk_stock_movement_lines_previous_quantity_gte0" CHECK ("previous_quantity" >= 0), CONSTRAINT "chk_stock_movement_lines_new_quantity_gte0" CHECK ("new_quantity" >= 0), CONSTRAINT "chk_stock_movement_lines_unit_cost_gte0" CHECK (("unit_cost" IS NULL OR "unit_cost" >= '0')), CONSTRAINT "chk_stock_movement_lines_total_value_gte0" CHECK (("total_value" IS NULL OR "total_value" >= '0')));

CREATE TABLE "stock_movements" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "reference_number" varchar(50) NOT NULL UNIQUE, "movement_type" varchar(20) NOT NULL, "status" varchar(20) NOT NULL, "created_at" datetime NOT NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "created_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "storage_locations" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "code" varchar(50) NOT NULL UNIQUE, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "aisle_id" bigint NOT NULL REFERENCES "aisles" ("id") DEFERRABLE INITIALLY DEFERRED, "rack_id" bigint NOT NULL REFERENCES "racks" ("id") DEFERRABLE INITIALLY DEFERRED, "shelf_id" bigint NOT NULL REFERENCES "shelves" ("id") DEFERRABLE INITIALLY DEFERRED, "zone_id" bigint NOT NULL REFERENCES "warehouse_zones" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "suppliers" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL UNIQUE, "code" varchar(20) NOT NULL UNIQUE, "description" varchar(500) NOT NULL, "address" text NOT NULL, "phone" varchar(30) NOT NULL, "email" varchar(100) NOT NULL, "tax_id" varchar(50) NOT NULL UNIQUE, "contact_person" varchar(100) NOT NULL, "payment_terms" varchar(50) NOT NULL, "credit_limit" decimal NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, CONSTRAINT "chk_suppliers_credit_limit_gte0" CHECK ("credit_limit" >= '0'));

CREATE TABLE "system_logs" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "log_id" varchar(50) NOT NULL UNIQUE, "level" varchar(20) NOT NULL, "message" text NOT NULL, "component" varchar(100) NOT NULL, "created_at" datetime NOT NULL, "branch_id" bigint NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "user_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "system_settings" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "key" varchar(100) NOT NULL UNIQUE, "value" text NOT NULL, "description" varchar(200) NOT NULL, "updated_at" datetime NOT NULL, "updated_by_id" bigint NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "tags" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(50) NOT NULL UNIQUE, "description" varchar(200) NOT NULL, "color" varchar(7) NOT NULL, "created_at" datetime NOT NULL);

CREATE TABLE "tax_rates" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(50) NOT NULL, "rate" decimal NOT NULL, "description" varchar(200) NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, CONSTRAINT "chk_tax_rates_rate_gte0" CHECK ("rate" >= '0'));

CREATE TABLE "tracking_events" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "tracking_number" varchar(50) NOT NULL UNIQUE, "event_type" varchar(20) NOT NULL, "description" varchar(200) NOT NULL, "location" varchar(200) NOT NULL, "occurred_at" datetime NOT NULL, "related_entity_type" varchar(50) NOT NULL, "related_entity_id" integer NULL, "created_at" datetime NOT NULL, "branch_id" bigint NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "trailers" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "trailer_type" varchar(50) NOT NULL, "length_feet" integer NULL, "capacity_pallets" integer NULL, "serial_number" varchar(50) NOT NULL UNIQUE, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "vehicle_id" bigint NOT NULL UNIQUE REFERENCES "vehicles" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_trailers_length_feet_gt0" CHECK (("length_feet" IS NULL OR "length_feet" > 0)), CONSTRAINT "chk_trailers_capacity_pallets_gt0" CHECK (("capacity_pallets" IS NULL OR "capacity_pallets" > 0)));

CREATE TABLE "trips" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "departure_time" datetime NOT NULL, "arrival_time" datetime NULL, "status" varchar(20) NOT NULL, "actual_distance_km" decimal NULL, "fuel_used_liters" decimal NULL, "fuel_cost" decimal NULL, "notes" text NOT NULL, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "driver_id" bigint NOT NULL REFERENCES "employees" ("id") DEFERRABLE INITIALLY DEFERRED, "route_id" bigint NOT NULL REFERENCES "routes" ("id") DEFERRABLE INITIALLY DEFERRED, "trailer_id" bigint NULL REFERENCES "trailers" ("id") DEFERRABLE INITIALLY DEFERRED, "vehicle_id" bigint NOT NULL REFERENCES "vehicles" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_trips_fuel_cost_gte0" CHECK (("fuel_cost" IS NULL OR "fuel_cost" >= '0')));

CREATE TABLE "user_profiles" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "employee_id" varchar(20) NULL UNIQUE, "phone" varchar(20) NOT NULL, "email_verified" bool NOT NULL, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "user_id" integer NOT NULL UNIQUE REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "user_profiles_role" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "userprofile_id" bigint NOT NULL REFERENCES "user_profiles" ("id") DEFERRABLE INITIALLY DEFERRED, "role_id" bigint NOT NULL REFERENCES "roles" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "vehicle_types" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(50) NOT NULL UNIQUE, "description" varchar(200) NOT NULL, "max_load_capacity" decimal NULL, "created_at" datetime NOT NULL, CONSTRAINT "chk_vehicle_types_max_load_capacity_gt0" CHECK (("max_load_capacity" IS NULL OR "max_load_capacity" > '0')));

CREATE TABLE "vehicles" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "license_plate" varchar(20) NOT NULL UNIQUE, "brand" varchar(100) NOT NULL, "model" varchar(100) NOT NULL, "year" integer NULL, "color" varchar(30) NOT NULL, "vin" varchar(50) NOT NULL UNIQUE, "registration_number" varchar(50) NOT NULL UNIQUE, "is_active" bool NOT NULL, "purchased_date" date NULL, "purchase_cost" decimal NULL, "created_at" datetime NOT NULL, "vehicle_type_id" bigint NOT NULL REFERENCES "vehicle_types" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_vehicles_purchase_cost_gte0" CHECK (("purchase_cost" IS NULL OR "purchase_cost" >= '0')));

CREATE TABLE "warehouse_zones" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(100) NOT NULL, "code" varchar(20) NOT NULL, "description" varchar(500) NOT NULL, "area_sqm" decimal NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_warehouse_zones_area_sqm_gt0" CHECK (("area_sqm" IS NULL OR "area_sqm" > '0')));

CREATE TABLE "warranties" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "warranty_id" varchar(50) NOT NULL UNIQUE, "purchase_date" date NULL, "warranty_start" date NOT NULL, "warranty_end" date NOT NULL, "terms" text NOT NULL, "is_active" bool NOT NULL, "created_at" datetime NOT NULL, "branch_id" bigint NOT NULL REFERENCES "branches" ("id") DEFERRABLE INITIALLY DEFERRED, "customer_id" bigint NULL REFERENCES "customers" ("id") DEFERRABLE INITIALLY DEFERRED, "product_id" bigint NOT NULL REFERENCES "products" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "chk_warranties_end_gte_start" CHECK ("warranty_end" >= ("warranty_start")));

CREATE INDEX "adjustment_lines_adjustment_id_a7c3d188" ON "adjustment_lines" ("adjustment_id");

CREATE UNIQUE INDEX "adjustment_lines_adjustment_id_product_id_storage_location_id_9a352371_uniq" ON "adjustment_lines" ("adjustment_id", "product_id", "storage_location_id");

CREATE INDEX "adjustment_lines_product_id_c2b0e2e9" ON "adjustment_lines" ("product_id");

CREATE INDEX "adjustment_lines_storage_location_id_420a775b" ON "adjustment_lines" ("storage_location_id");

CREATE UNIQUE INDEX "aisles_zone_id_code_b294cc7e_uniq" ON "aisles" ("zone_id", "code");

CREATE INDEX "aisles_zone_id_d2344f3a" ON "aisles" ("zone_id");

CREATE INDEX "announcements_created_by_id_191f571f" ON "announcements" ("created_by_id");

CREATE INDEX "announcements_target_audience_announcement_id_51cb7739" ON "announcements_target_audience" ("announcement_id");

CREATE UNIQUE INDEX "announcements_target_audience_announcement_id_userprofile_id_43d69ab5_uniq" ON "announcements_target_audience" ("announcement_id", "userprofile_id");

CREATE INDEX "announcements_target_audience_userprofile_id_a38b76f1" ON "announcements_target_audience" ("userprofile_id");

CREATE INDEX "attendance_records_branch_id_78e8c183" ON "attendance_records" ("branch_id");

CREATE INDEX "attendance_records_employee_id_4084fb3e" ON "attendance_records" ("employee_id");

CREATE INDEX "audits_auditor_id_e1bf3365" ON "audits" ("auditor_id");

CREATE INDEX "audits_branch_id_9962c7f4" ON "audits" ("branch_id");

CREATE INDEX "branches_company_id_c17fd5ca" ON "branches" ("company_id");

CREATE UNIQUE INDEX "branches_name_company_id_bf09a458_uniq" ON "branches" ("name", "company_id");

CREATE INDEX "customer_complaints_branch_id_c64d51f9" ON "customer_complaints" ("branch_id");

CREATE INDEX "customer_complaints_customer_id_f2845e54" ON "customer_complaints" ("customer_id");

CREATE INDEX "customer_complaints_product_id_de935d80" ON "customer_complaints" ("product_id");

CREATE INDEX "customer_complaints_resolved_by_id_1c2e57c6" ON "customer_complaints" ("resolved_by_id");

CREATE INDEX "damage_lines_damage_report_id_4f9cab88" ON "damage_lines" ("damage_report_id");

CREATE UNIQUE INDEX "damage_lines_damage_report_id_product_id_542620f7_uniq" ON "damage_lines" ("damage_report_id", "product_id");

CREATE INDEX "damage_lines_product_id_c0a849b4" ON "damage_lines" ("product_id");

CREATE INDEX "damage_lines_storage_location_id_99cc4b5b" ON "damage_lines" ("storage_location_id");

CREATE INDEX "damage_reports_branch_id_c59a83b6" ON "damage_reports" ("branch_id");

CREATE INDEX "damage_reports_reported_by_id_a71b9503" ON "damage_reports" ("reported_by_id");

CREATE INDEX "delivery_note_lines_delivery_note_id_bf8f6e72" ON "delivery_note_lines" ("delivery_note_id");

CREATE UNIQUE INDEX "delivery_note_lines_delivery_note_id_product_id_0087afca_uniq" ON "delivery_note_lines" ("delivery_note_id", "product_id");

CREATE INDEX "delivery_note_lines_product_id_366c9b2b" ON "delivery_note_lines" ("product_id");

CREATE INDEX "delivery_notes_branch_id_528eea1e" ON "delivery_notes" ("branch_id");

CREATE INDEX "delivery_notes_delivered_by_id_62a119d3" ON "delivery_notes" ("delivered_by_id");

CREATE INDEX "delivery_notes_sales_order_id_6e520e3c" ON "delivery_notes" ("sales_order_id");

CREATE INDEX "departments_branch_id_a7dda1c5" ON "departments" ("branch_id");

CREATE INDEX "departments_head_id_05e94922" ON "departments" ("head_id");

CREATE UNIQUE INDEX "departments_name_branch_id_28f69dab_uniq" ON "departments" ("name", "branch_id");

CREATE INDEX "driver_assignments_employee_id_c6e8e658" ON "driver_assignments" ("employee_id");

CREATE INDEX "driver_assignments_trip_id_44c7701b" ON "driver_assignments" ("trip_id");

CREATE INDEX "employee_schedules_employee_id_560fb9a1" ON "employee_schedules" ("employee_id");

CREATE INDEX "employee_schedules_shift_id_5d82f4a7" ON "employee_schedules" ("shift_id");

CREATE INDEX "employees_branch_id_0d363fc8" ON "employees" ("branch_id");

CREATE INDEX "employees_department_id_e0a596e3" ON "employees" ("department_id");

CREATE INDEX "fuel_records_trip_id_a9372177" ON "fuel_records" ("trip_id");

CREATE INDEX "idx_aisles_code" ON "aisles" ("code");

CREATE INDEX "idx_aisles_created_at" ON "aisles" ("created_at");

CREATE INDEX "idx_announcements_created_at" ON "announcements" ("created_at");

CREATE INDEX "idx_audits_audit_date" ON "audits" ("audit_date");

CREATE INDEX "idx_audits_created_at" ON "audits" ("created_at");

CREATE INDEX "idx_audits_status" ON "audits" ("status");

CREATE INDEX "idx_branches_code" ON "branches" ("code");

CREATE INDEX "idx_branches_created_at" ON "branches" ("created_at");

CREATE INDEX "idx_brands_code" ON "brands" ("code");

CREATE INDEX "idx_brands_created_at" ON "brands" ("created_at");

CREATE INDEX "idx_companies_code" ON "companies" ("code");

CREATE INDEX "idx_companies_created_at" ON "companies" ("created_at");

CREATE INDEX "idx_customer_compl_created_at" ON "customer_complaints" ("created_at");

CREATE INDEX "idx_customer_compl_status" ON "customer_complaints" ("status");

CREATE INDEX "idx_customers_code" ON "customers" ("code");

CREATE INDEX "idx_customers_created_at" ON "customers" ("created_at");

CREATE INDEX "idx_damage_reports_status" ON "damage_reports" ("status");

CREATE INDEX "idx_delivery_notes_created_at" ON "delivery_notes" ("created_at");

CREATE INDEX "idx_delivery_notes_status" ON "delivery_notes" ("status");

CREATE INDEX "idx_departments_code" ON "departments" ("code");

CREATE INDEX "idx_departments_created_at" ON "departments" ("created_at");

CREATE INDEX "idx_driver_assignm_status" ON "driver_assignments" ("status");

CREATE INDEX "idx_employee_sched_created_at" ON "employee_schedules" ("created_at");

CREATE INDEX "idx_employees_created_at" ON "employees" ("created_at");

CREATE INDEX "idx_inventory_adju_created_at" ON "inventory_adjustments" ("created_at");

CREATE INDEX "idx_inventory_adju_status" ON "inventory_adjustments" ("status");

CREATE INDEX "idx_inventory_coun_count_date" ON "inventory_counts" ("count_date");

CREATE INDEX "idx_inventory_coun_created_at" ON "inventory_counts" ("created_at");

CREATE INDEX "idx_inventory_coun_status" ON "inventory_counts" ("status");

CREATE INDEX "idx_invoices_created_at" ON "invoices" ("created_at");

CREATE INDEX "idx_invoices_invoice_id" ON "invoices" ("invoice_id");

CREATE INDEX "idx_invoices_status" ON "invoices" ("status");

CREATE INDEX "idx_leave_requests_created_at" ON "leave_requests" ("created_at");

CREATE INDEX "idx_leave_requests_status" ON "leave_requests" ("status");

CREATE INDEX "idx_loading_tasks_created_at" ON "loading_tasks" ("created_at");

CREATE INDEX "idx_loading_tasks_status" ON "loading_tasks" ("status");

CREATE INDEX "idx_lots_batches_created_at" ON "lots_batches" ("created_at");

CREATE INDEX "idx_lots_batches_expiration" ON "lots_batches" ("expiration_date");

CREATE INDEX "idx_maintenance_jo_created_at" ON "maintenance_jobs" ("created_at");

CREATE INDEX "idx_maintenance_jo_scheduled_" ON "maintenance_jobs" ("scheduled_date");

CREATE INDEX "idx_notifications_created_at" ON "notifications" ("created_at");

CREATE INDEX "idx_packing_tasks_created_at" ON "packing_tasks" ("created_at");

CREATE INDEX "idx_packing_tasks_status" ON "packing_tasks" ("status");

CREATE INDEX "idx_payments_created_at" ON "payments" ("created_at");

CREATE INDEX "idx_payments_payment_id" ON "payments" ("payment_id");

CREATE INDEX "idx_picking_tasks_created_at" ON "picking_tasks" ("created_at");

CREATE INDEX "idx_picking_tasks_status" ON "picking_tasks" ("status");

CREATE INDEX "idx_product_catego_code" ON "product_categories" ("code");

CREATE INDEX "idx_product_catego_created_at" ON "product_categories" ("created_at");

CREATE INDEX "idx_product_varian_created_at" ON "product_variants" ("created_at");

CREATE INDEX "idx_products_created_at" ON "products" ("created_at");

CREATE INDEX "idx_products_sku" ON "products" ("sku");

CREATE INDEX "idx_purchase_order_created_at" ON "purchase_orders" ("created_at");

CREATE INDEX "idx_purchase_order_expected_d" ON "purchase_orders" ("expected_delivery");

CREATE INDEX "idx_purchase_order_order_date" ON "purchase_orders" ("order_date");

CREATE INDEX "idx_purchase_order_status" ON "purchase_orders" ("status");

CREATE INDEX "idx_racks_created_at" ON "racks" ("created_at");

CREATE INDEX "idx_racks_level" ON "racks" ("level");

CREATE INDEX "idx_replenishments_created_at" ON "replenishments" ("created_at");

CREATE INDEX "idx_replenishments_status" ON "replenishments" ("status");

CREATE INDEX "idx_reservations_created_at" ON "reservations" ("created_at");

CREATE INDEX "idx_return_request_created_at" ON "return_requests" ("created_at");

CREATE INDEX "idx_return_request_status" ON "return_requests" ("status");

CREATE INDEX "idx_roles_created_at" ON "roles" ("created_at");

CREATE INDEX "idx_route_stops_created_at" ON "route_stops" ("created_at");

CREATE INDEX "idx_routes_created_at" ON "routes" ("created_at");

CREATE INDEX "idx_sales_orders_created_at" ON "sales_orders" ("created_at");

CREATE INDEX "idx_sales_orders_expected_d" ON "sales_orders" ("expected_delivery");

CREATE INDEX "idx_sales_orders_order_date" ON "sales_orders" ("order_date");

CREATE INDEX "idx_sales_orders_order_numb" ON "sales_orders" ("order_number");

CREATE INDEX "idx_sales_orders_status" ON "sales_orders" ("status");

CREATE INDEX "idx_shelves_created_at" ON "shelves" ("created_at");

CREATE INDEX "idx_shelves_level" ON "shelves" ("level");

CREATE INDEX "idx_shifts_created_at" ON "shifts" ("created_at");

CREATE INDEX "idx_shipments_created_at" ON "shipments" ("created_at");

CREATE INDEX "idx_shipments_shipment_i" ON "shipments" ("shipment_id");

CREATE INDEX "idx_shipments_status" ON "shipments" ("status");

CREATE INDEX "idx_stock_movement_created_at" ON "stock_movements" ("created_at");

CREATE INDEX "idx_stock_movement_reference_" ON "stock_movements" ("reference_number");

CREATE INDEX "idx_stock_movement_status" ON "stock_movements" ("status");

CREATE INDEX "idx_storage_locati_code" ON "storage_locations" ("code");

CREATE INDEX "idx_storage_locati_created_at" ON "storage_locations" ("created_at");

CREATE INDEX "idx_suppliers_code" ON "suppliers" ("code");

CREATE INDEX "idx_suppliers_created_at" ON "suppliers" ("created_at");

CREATE INDEX "idx_system_logs_created_at" ON "system_logs" ("created_at");

CREATE INDEX "idx_system_logs_level" ON "system_logs" ("level");

CREATE INDEX "idx_tags_created_at" ON "tags" ("created_at");

CREATE INDEX "idx_tax_rates_created_at" ON "tax_rates" ("created_at");

CREATE INDEX "idx_tracking_event_created_at" ON "tracking_events" ("created_at");

CREATE INDEX "idx_tracking_event_tracking_n" ON "tracking_events" ("tracking_number");

CREATE INDEX "idx_trailers_created_at" ON "trailers" ("created_at");

CREATE INDEX "idx_trips_created_at" ON "trips" ("created_at");

CREATE INDEX "idx_trips_status" ON "trips" ("status");

CREATE INDEX "idx_user_profiles_created_at" ON "user_profiles" ("created_at");

CREATE INDEX "idx_vehicle_types_created_at" ON "vehicle_types" ("created_at");

CREATE INDEX "idx_vehicles_created_at" ON "vehicles" ("created_at");

CREATE INDEX "idx_warehouse_zone_code" ON "warehouse_zones" ("code");

CREATE INDEX "idx_warehouse_zone_created_at" ON "warehouse_zones" ("created_at");

CREATE INDEX "idx_warranties_created_at" ON "warranties" ("created_at");

CREATE INDEX "inspection_lines_inspection_id_acfddbc6" ON "inspection_lines" ("inspection_id");

CREATE UNIQUE INDEX "inspection_lines_inspection_id_product_id_e5b60214_uniq" ON "inspection_lines" ("inspection_id", "product_id");

CREATE INDEX "inspection_lines_product_id_f2cdc163" ON "inspection_lines" ("product_id");

CREATE INDEX "inventory_adjustments_adjusted_by_id_7b4b7d52" ON "inventory_adjustments" ("adjusted_by_id");

CREATE INDEX "inventory_adjustments_approved_by_id_235b6785" ON "inventory_adjustments" ("approved_by_id");

CREATE INDEX "inventory_adjustments_branch_id_28a69be5" ON "inventory_adjustments" ("branch_id");

CREATE INDEX "inventory_count_lines_checked_by_id_6b5b7155" ON "inventory_count_lines" ("checked_by_id");

CREATE INDEX "inventory_count_lines_count_id_7c0ab7c9" ON "inventory_count_lines" ("count_id");

CREATE UNIQUE INDEX "inventory_count_lines_count_id_storage_location_id_8ffe8013_uniq" ON "inventory_count_lines" ("count_id", "storage_location_id");

CREATE INDEX "inventory_count_lines_storage_location_id_441682ce" ON "inventory_count_lines" ("storage_location_id");

CREATE INDEX "inventory_counts_branch_id_8061a7ec" ON "inventory_counts" ("branch_id");

CREATE INDEX "inventory_counts_zone_id_914e16c5" ON "inventory_counts" ("zone_id");

CREATE INDEX "invoice_lines_invoice_id_9a48de71" ON "invoice_lines" ("invoice_id");

CREATE UNIQUE INDEX "invoice_lines_invoice_id_description_2d43d934_uniq" ON "invoice_lines" ("invoice_id", "description");

CREATE INDEX "invoices_branch_id_4ca5469b" ON "invoices" ("branch_id");

CREATE INDEX "invoices_created_by_id_ae2b3bef" ON "invoices" ("created_by_id");

CREATE INDEX "invoices_purchase_order_id_f19cfb58" ON "invoices" ("purchase_order_id");

CREATE INDEX "invoices_sales_order_id_69a2174a" ON "invoices" ("sales_order_id");

CREATE INDEX "invoices_tax_rate_id_653189ea" ON "invoices" ("tax_rate_id");

CREATE INDEX "leave_requests_approved_by_id_6227f699" ON "leave_requests" ("approved_by_id");

CREATE INDEX "leave_requests_employee_id_bb0575f2" ON "leave_requests" ("employee_id");

CREATE INDEX "loading_task_lines_loading_task_id_5c9d6620" ON "loading_task_lines" ("loading_task_id");

CREATE UNIQUE INDEX "loading_task_lines_loading_task_id_product_id_be3352a2_uniq" ON "loading_task_lines" ("loading_task_id", "product_id");

CREATE INDEX "loading_task_lines_product_id_c54fcc6c" ON "loading_task_lines" ("product_id");

CREATE INDEX "loading_task_lines_storage_location_id_4d1358ce" ON "loading_task_lines" ("storage_location_id");

CREATE INDEX "loading_tasks_branch_id_6ebb8fab" ON "loading_tasks" ("branch_id");

CREATE INDEX "loading_tasks_created_by_id_4b1f614f" ON "loading_tasks" ("created_by_id");

CREATE INDEX "loading_tasks_shipment_id_edbca646" ON "loading_tasks" ("shipment_id");

CREATE INDEX "lots_batches_product_id_343facf6" ON "lots_batches" ("product_id");

CREATE UNIQUE INDEX "lots_batches_product_id_lot_number_batch_number_4343b5fc_uniq" ON "lots_batches" ("product_id", "lot_number", "batch_number");

CREATE INDEX "maintenance_jobs_vehicle_id_89b010a1" ON "maintenance_jobs" ("vehicle_id");

CREATE INDEX "notifications_recipient_id_e1133bac" ON "notifications" ("recipient_id");

CREATE INDEX "packing_task_lines_packing_task_id_d5f84d3c" ON "packing_task_lines" ("packing_task_id");

CREATE UNIQUE INDEX "packing_task_lines_packing_task_id_product_id_fd48ccea_uniq" ON "packing_task_lines" ("packing_task_id", "product_id");

CREATE INDEX "packing_task_lines_product_id_269d817d" ON "packing_task_lines" ("product_id");

CREATE INDEX "packing_task_lines_storage_location_id_ba48e1f4" ON "packing_task_lines" ("storage_location_id");

CREATE INDEX "packing_tasks_branch_id_ff89adf6" ON "packing_tasks" ("branch_id");

CREATE INDEX "packing_tasks_created_by_id_50fa70db" ON "packing_tasks" ("created_by_id");

CREATE INDEX "packing_tasks_shipment_id_5968dc85" ON "packing_tasks" ("shipment_id");

CREATE INDEX "payments_branch_id_27ec1df4" ON "payments" ("branch_id");

CREATE INDEX "payments_invoice_id_09b5e2bf" ON "payments" ("invoice_id");

CREATE INDEX "payments_recorded_by_id_60d2f94d" ON "payments" ("recorded_by_id");

CREATE INDEX "picking_task_lines_picking_task_id_104a58a6" ON "picking_task_lines" ("picking_task_id");

CREATE UNIQUE INDEX "picking_task_lines_picking_task_id_product_id_ffd48623_uniq" ON "picking_task_lines" ("picking_task_id", "product_id");

CREATE INDEX "picking_task_lines_product_id_f5570db4" ON "picking_task_lines" ("product_id");

CREATE INDEX "picking_task_lines_storage_location_id_c01f4b8d" ON "picking_task_lines" ("storage_location_id");

CREATE INDEX "picking_tasks_branch_id_99feb590" ON "picking_tasks" ("branch_id");

CREATE INDEX "picking_tasks_created_by_id_7e0669a2" ON "picking_tasks" ("created_by_id");

CREATE INDEX "picking_tasks_sales_order_id_db74af6a" ON "picking_tasks" ("sales_order_id");

CREATE INDEX "product_categories_parent_id_22d4dfe1" ON "product_categories" ("parent_id");

CREATE INDEX "product_tags_product_id_138ace6f" ON "product_tags" ("product_id");

CREATE INDEX "product_tags_tag_id_dd3a8625" ON "product_tags" ("tag_id");

CREATE INDEX "product_variants_product_id_019d9f04" ON "product_variants" ("product_id");

CREATE INDEX "products_brand_id_7e90a5c4" ON "products" ("brand_id");

CREATE INDEX "products_category_id_a7a3a156" ON "products" ("category_id");

CREATE INDEX "purchase_order_lines_product_id_fbb34d3a" ON "purchase_order_lines" ("product_id");

CREATE INDEX "purchase_order_lines_purchase_order_id_e4210081" ON "purchase_order_lines" ("purchase_order_id");

CREATE UNIQUE INDEX "purchase_order_lines_purchase_order_id_product_id_f2bc9cf3_uniq" ON "purchase_order_lines" ("purchase_order_id", "product_id");

CREATE INDEX "purchase_orders_branch_id_4f141362" ON "purchase_orders" ("branch_id");

CREATE INDEX "purchase_orders_created_by_id_e9edd3e0" ON "purchase_orders" ("created_by_id");

CREATE INDEX "purchase_orders_supplier_id_ea68c110" ON "purchase_orders" ("supplier_id");

CREATE INDEX "quality_inspections_branch_id_e5575fab" ON "quality_inspections" ("branch_id");

CREATE INDEX "quality_inspections_inspected_by_id_8d2d0141" ON "quality_inspections" ("inspected_by_id");

CREATE INDEX "racks_aisle_id_e05f0fc0" ON "racks" ("aisle_id");

CREATE UNIQUE INDEX "racks_aisle_id_level_2cb122ba_uniq" ON "racks" ("aisle_id", "level");

CREATE INDEX "replenishment_lines_product_id_a95257e0" ON "replenishment_lines" ("product_id");

CREATE INDEX "replenishment_lines_replenishment_id_eeee77e3" ON "replenishment_lines" ("replenishment_id");

CREATE UNIQUE INDEX "replenishment_lines_replenishment_id_product_id_storage_location_id_3f83c286_uniq" ON "replenishment_lines" ("replenishment_id", "product_id", "storage_location_id");

CREATE INDEX "replenishment_lines_storage_location_id_b194ef45" ON "replenishment_lines" ("storage_location_id");

CREATE INDEX "replenishments_branch_id_6f5c6411" ON "replenishments" ("branch_id");

CREATE INDEX "replenishments_created_by_id_a7a17fcf" ON "replenishments" ("created_by_id");

CREATE INDEX "reservation_lines_product_id_e267fb50" ON "reservation_lines" ("product_id");

CREATE INDEX "reservation_lines_reservation_id_3aca42d4" ON "reservation_lines" ("reservation_id");

CREATE UNIQUE INDEX "reservation_lines_reservation_id_product_id_storage_location_id_048336c1_uniq" ON "reservation_lines" ("reservation_id", "product_id", "storage_location_id");

CREATE INDEX "reservation_lines_storage_location_id_07131938" ON "reservation_lines" ("storage_location_id");

CREATE INDEX "reservations_created_by_id_1ae3aac2" ON "reservations" ("created_by_id");

CREATE INDEX "return_lines_product_id_4dafcbdc" ON "return_lines" ("product_id");

CREATE INDEX "return_lines_return_request_id_cba889a1" ON "return_lines" ("return_request_id");

CREATE UNIQUE INDEX "return_lines_return_request_id_product_id_ff59f1ba_uniq" ON "return_lines" ("return_request_id", "product_id");

CREATE INDEX "return_lines_storage_location_id_94034513" ON "return_lines" ("storage_location_id");

CREATE INDEX "return_requests_branch_id_98b9f7fd" ON "return_requests" ("branch_id");

CREATE INDEX "return_requests_customer_id_8873a0b7" ON "return_requests" ("customer_id");

CREATE INDEX "return_requests_processed_by_id_e1c2c59f" ON "return_requests" ("processed_by_id");

CREATE INDEX "return_requests_sales_order_id_3a028d40" ON "return_requests" ("sales_order_id");

CREATE INDEX "roles_permissions_permission_id_1f74cd91" ON "roles_permissions" ("permission_id");

CREATE INDEX "roles_permissions_role_id_e913de52" ON "roles_permissions" ("role_id");

CREATE UNIQUE INDEX "roles_permissions_role_id_permission_id_d2305313_uniq" ON "roles_permissions" ("role_id", "permission_id");

CREATE INDEX "route_stops_route_id_17c8f53f" ON "route_stops" ("route_id");

CREATE UNIQUE INDEX "route_stops_route_id_sequence_01a1e016_uniq" ON "route_stops" ("route_id", "sequence");

CREATE INDEX "routes_destination_branch_id_a7119812" ON "routes" ("destination_branch_id");

CREATE INDEX "routes_origin_branch_id_ed567009" ON "routes" ("origin_branch_id");

CREATE INDEX "sales_order_lines_product_id_cf05415b" ON "sales_order_lines" ("product_id");

CREATE INDEX "sales_order_lines_sales_order_id_b19efb10" ON "sales_order_lines" ("sales_order_id");

CREATE UNIQUE INDEX "sales_order_lines_sales_order_id_product_id_cf123cc1_uniq" ON "sales_order_lines" ("sales_order_id", "product_id");

CREATE INDEX "sales_order_lines_warehouse_location_id_413bb927" ON "sales_order_lines" ("warehouse_location_id");

CREATE INDEX "sales_orders_branch_id_cc66b825" ON "sales_orders" ("branch_id");

CREATE INDEX "sales_orders_created_by_id_e682ebf4" ON "sales_orders" ("created_by_id");

CREATE INDEX "sales_orders_customer_id_05ddd68a" ON "sales_orders" ("customer_id");

CREATE INDEX "shelves_rack_id_c86137fe" ON "shelves" ("rack_id");

CREATE UNIQUE INDEX "shelves_rack_id_level_b65b32e1_uniq" ON "shelves" ("rack_id", "level");

CREATE INDEX "shipment_lines_product_id_2e547574" ON "shipment_lines" ("product_id");

CREATE INDEX "shipment_lines_shipment_id_cd6f7d7a" ON "shipment_lines" ("shipment_id");

CREATE UNIQUE INDEX "shipment_lines_shipment_id_product_id_f106a630_uniq" ON "shipment_lines" ("shipment_id", "product_id");

CREATE INDEX "shipment_lines_warehouse_location_id_629c7d08" ON "shipment_lines" ("warehouse_location_id");

CREATE INDEX "shipments_branch_id_1a9a34d5" ON "shipments" ("branch_id");

CREATE INDEX "shipments_created_by_id_a64f6e7f" ON "shipments" ("created_by_id");

CREATE INDEX "shipments_customer_id_7474fdb4" ON "shipments" ("customer_id");

CREATE INDEX "shipments_route_id_d065ca8d" ON "shipments" ("route_id");

CREATE INDEX "shipments_vehicle_id_27f16cdb" ON "shipments" ("vehicle_id");

CREATE INDEX "stock_movement_lines_movement_id_a8aaca20" ON "stock_movement_lines" ("movement_id");

CREATE UNIQUE INDEX "stock_movement_lines_movement_id_product_id_storage_location_id_239d0c7b_uniq" ON "stock_movement_lines" ("movement_id", "product_id", "storage_location_id");

CREATE INDEX "stock_movement_lines_product_id_e4598c23" ON "stock_movement_lines" ("product_id");

CREATE INDEX "stock_movement_lines_storage_location_id_f0779f15" ON "stock_movement_lines" ("storage_location_id");

CREATE INDEX "stock_movements_branch_id_7d9f9df8" ON "stock_movements" ("branch_id");

CREATE INDEX "stock_movements_created_by_id_65c51cea" ON "stock_movements" ("created_by_id");

CREATE INDEX "storage_locations_aisle_id_a014ac5b" ON "storage_locations" ("aisle_id");

CREATE INDEX "storage_locations_rack_id_db659508" ON "storage_locations" ("rack_id");

CREATE INDEX "storage_locations_shelf_id_1ceb00b9" ON "storage_locations" ("shelf_id");

CREATE INDEX "storage_locations_zone_id_f6b410c6" ON "storage_locations" ("zone_id");

CREATE INDEX "system_logs_branch_id_930083be" ON "system_logs" ("branch_id");

CREATE INDEX "system_logs_user_id_77b716fd" ON "system_logs" ("user_id");

CREATE INDEX "system_settings_updated_by_id_cf1dfbba" ON "system_settings" ("updated_by_id");

CREATE INDEX "tracking_events_branch_id_559b9dee" ON "tracking_events" ("branch_id");

CREATE INDEX "trips_driver_id_31c8eeda" ON "trips" ("driver_id");

CREATE INDEX "trips_route_id_715fed1b" ON "trips" ("route_id");

CREATE INDEX "trips_trailer_id_12208034" ON "trips" ("trailer_id");

CREATE INDEX "trips_vehicle_id_00865df5" ON "trips" ("vehicle_id");

CREATE INDEX "user_profiles_role_role_id_f1aa252c" ON "user_profiles_role" ("role_id");

CREATE INDEX "user_profiles_role_userprofile_id_27697eb4" ON "user_profiles_role" ("userprofile_id");

CREATE UNIQUE INDEX "user_profiles_role_userprofile_id_role_id_097f5253_uniq" ON "user_profiles_role" ("userprofile_id", "role_id");

CREATE INDEX "vehicles_vehicle_type_id_45741935" ON "vehicles" ("vehicle_type_id");

CREATE INDEX "warehouse_zones_branch_id_ea9f3c99" ON "warehouse_zones" ("branch_id");

CREATE UNIQUE INDEX "warehouse_zones_name_branch_id_e9d9553f_uniq" ON "warehouse_zones" ("name", "branch_id");

CREATE INDEX "warranties_branch_id_46c3eb3a" ON "warranties" ("branch_id");

CREATE INDEX "warranties_customer_id_6dd56a11" ON "warranties" ("customer_id");

CREATE INDEX "warranties_product_id_0623a85a" ON "warranties" ("product_id");

