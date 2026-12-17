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
