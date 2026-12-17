# Enterprise Warehouse & Logistics Management System (WMS) — Handover Guide

**Course:** CNC 314 — Database Systems (E-JUST, Dr. Mohamed Issa)  
**Framework:** Django 6.1.4 + SQLite (`db.sqlite3`)  
**Schema Scale:** 76 Models, 147 Relationships, 72 `CHECK` Constraints, 99 Explicit Indexes, 6 SQL Views

---

## Quick Start

```powershell
pip install -r requirements.txt
python manage.py migrate
python seed_db.py
python manage.py runserver
```

- **WMS Control Tower Dashboard:** http://127.0.0.1:8000/ (includes Live SQL Reports & Views)
- **Django Admin Portal:** http://127.0.0.1:8000/admin/

---

## Demo RBAC Credentials (4 Least-Privilege Roles)

| Role / Group | Username | Password | Access Scope |
|---|---|---|---|
| **WMS Admin** | `admin` | `admin123` | Full superuser & schema/RBAC administration |
| **Warehouse Manager** | `manager` | `manager123` | Operational read/write across WMS models (no delete) |
| **Inventory Clerk** | `clerk` | `clerk123` | Scoped to inventory, stock movements, cycle counts, pick/pack/load |
| **Report Viewer** | `viewer` | `viewer123` | Strictly read-only (`view_*`) access across WMS models |

Re-apply RBAC anytime via `python manage.py setup_rbac` or `python seed_db.py`.

---

## SQL Scripts (`sql/`)

| File | Purpose |
|---|---|
| `sql/schema.sql` | Reference DDL for WMS tables |
| `sql/views.sql` | 6 executable SQLite views (`inventory_summary`, `shipment_status`, `v_low_stock_alerts`, `v_warehouse_bin_utilization`, `v_supplier_fulfillment_scorecard`, `v_fleet_maintenance_status`) + Oracle/SQL Server `CREATE SYNONYM` reference |
| `sql/queries.sql` | 10 R#4 DQL reporting queries (`INNER JOIN`, `LEFT JOIN`, `GROUP BY` + `HAVING`, `COUNT/SUM/AVG/MIN/MAX`, `EXISTS`, `IN`, `BETWEEN`, `LIKE`, `UNION`, correlated subqueries) |
| `sql/seed_data.sql` | Idempotent DML showcase (`INSERT`, `UPDATE`, `DELETE` with FK integrity) |
| `sql/user_control.sql` | DCL showcase (`CREATE ROLE`, `CREATE USER`, `GRANT`, `REVOKE`) |

---

## Academic Deliverables (`docs/`)

| Deliverable | File | Contents |
|---|---|---|
| **R1** | `docs/R1_Requirements.md` | Scope, business rules, 10-domain functional/non-functional requirements, Three-Schema Architecture & user classification (Lecture #02) |
| **R2** | `docs/R2_ERD_A3.html` & `docs/R2_ERD.mmd` | Full 76-entity / 147-relationship ERD formatted for A3 Landscape printing with Chen/Elmasri concepts (Lecture #03) |
| **R3** | `docs/R3_Data_Dictionary_and_Normalization.md` | ERM-to-Relational Mapping (Lecture #05), 1NF->2NF->3NF Normalization Proofs (Lectures #06-#07), and full 76-table Data Dictionary |
| **R4** | `docs/R4_DQL_and_Relational_Algebra.md` | All 10 DQL queries paired with Relational Algebra expressions (Lecture #10) and live `db.sqlite3` sample outputs |
