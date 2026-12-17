from pathlib import Path

from django.apps import apps
from django.conf import settings
from django.core.exceptions import FieldError
from django.db import DatabaseError, connection
from django.shortcuts import render

# Logical WMS domain buckets mapping every model in the `warehouse` app.
# Keys are display titles; values define icon, badge color, and ordered model names.
DOMAIN_DEFINITIONS = [
    {
        "id": "inventory",
        "title": "Inventory & Catalog",
        "icon": "bi-boxes",
        "color": "primary",
        "models": [
            "Product", "ProductCategory", "Brand", "ProductVariant",
            "LotBatch", "Tag", "ProductTag",
            "InventoryCount", "InventoryCountLine",
            "StockMovement", "StockMovementLine",
            "Reservation", "ReservationLine",
            "InventoryAdjustment", "AdjustmentLine",
            "Replenishment", "ReplenishmentLine",
        ],
    },
    {
        "id": "storage",
        "title": "Warehouses & Storage",
        "icon": "bi-building-gear",
        "color": "info",
        "models": [
            "Company", "Branch", "Department",
            "WarehouseZone", "Aisle", "Rack", "Shelf", "StorageLocation",
        ],
    },
    {
        "id": "inbound",
        "title": "Inbound & Procurement",
        "icon": "bi-box-arrow-in-down",
        "color": "success",
        "models": [
            "Supplier", "PurchaseOrder", "PurchaseOrderLine",
            "QualityInspection", "InspectionLine",
        ],
    },
    {
        "id": "outbound",
        "title": "Outbound & Fulfillment",
        "icon": "bi-box-arrow-up-right",
        "color": "warning",
        "models": [
            "Customer", "SalesOrder", "SalesOrderLine",
            "PickingTask", "PickingTaskLine",
            "PackingTask", "PackingTaskLine",
            "LoadingTask", "LoadingTaskLine",
            "DeliveryNote", "DeliveryNoteLine",
            "Shipment", "ShipmentLine",
        ],
    },
    {
        "id": "fleet",
        "title": "Fleet & Logistics",
        "icon": "bi-truck",
        "color": "secondary",
        "models": [
            "VehicleType", "Vehicle", "Trailer",
            "Route", "RouteStop", "Trip",
            "DriverAssignment", "FuelRecord", "MaintenanceJob",
        ],
    },
    {
        "id": "finance",
        "title": "Returns, Finance & CRM",
        "icon": "bi-receipt",
        "color": "danger",
        "models": [
            "ReturnRequest", "ReturnLine",
            "DamageReport", "DamageLine",
            "Warranty", "CustomerComplaint",
            "Invoice", "InvoiceLine", "Payment", "TaxRate",
        ],
    },
    {
        "id": "operations",
        "title": "Operations, HR & Logs",
        "icon": "bi-shield-check",
        "color": "dark",
        "models": [
            "Role", "Permission", "UserProfile",
            "Employee", "Shift", "EmployeeSchedule",
            "AttendanceRecord", "LeaveRequest",
            "TrackingEvent", "Audit",
            "Notification", "Announcement",
            "SystemSetting", "SystemLog",
        ],
    },
]


def _safe_count(model, **filters):
    """Return queryset count safely without raising on empty/missing tables."""
    try:
        qs = model.objects.filter(**filters) if filters else model.objects.all()
        return qs.count()
    except (DatabaseError, FieldError, AttributeError, TypeError, ValueError):
        return 0


def _get_model(name):
    """Safely look up a model in the `warehouse` app by class name."""
    try:
        return apps.get_model("warehouse", name)
    except LookupError:
        return None


def _build_entity_catalog():
    """Build grouped domain buckets and a flat list of all warehouse models."""
    all_models = list(apps.get_app_config("warehouse").get_models())
    model_to_domain = {}
    for domain in DOMAIN_DEFINITIONS:
        for model_name in domain["models"]:
            model_to_domain[model_name] = domain["id"]

    entities = []
    domain_map = {
        d["id"]: {
            "id": d["id"],
            "title": d["title"],
            "icon": d["icon"],
            "color": d["color"],
            "entities": [],
            "total_records": 0,
        }
        for d in DOMAIN_DEFINITIONS
    }

    total_records = 0
    for model in all_models:
        count = _safe_count(model)
        total_records += count
        domain_id = model_to_domain.get(model.__name__, "operations")
        domain_info = domain_map[domain_id]

        entity = {
            "name": model.__name__,
            "verbose_name": str(model._meta.verbose_name).title(),
            "verbose_name_plural": str(model._meta.verbose_name_plural).title(),
            "table_name": model._meta.db_table,
            "model_name": model._meta.model_name,
            "app_label": model._meta.app_label,
            "count": count,
            "domain_id": domain_id,
            "domain_title": domain_info["title"],
            "domain_color": domain_info["color"],
            "admin_url": f"/admin/{model._meta.app_label}/{model._meta.model_name}/",
            "admin_add_url": f"/admin/{model._meta.app_label}/{model._meta.model_name}/add/",
        }
        entities.append(entity)
        domain_info["entities"].append(entity)
        domain_info["total_records"] += count

    # Preserve canonical domain order and sort entities within each domain
    domain_groups = []
    for d in DOMAIN_DEFINITIONS:
        group = domain_map[d["id"]]
        order_index = {name: idx for idx, name in enumerate(d["models"])}
        group["entities"].sort(key=lambda e: (order_index.get(e["name"], 999), e["name"]))
        group["entity_count"] = len(group["entities"])
        domain_groups.append(group)

    entities.sort(key=lambda e: (-e["count"], e["name"]))
    return domain_groups, entities, len(all_models), total_records


def _build_operational_alerts(total_records):
    """Build high-contrast operational alerts from live database conditions."""
    alerts = []

    maintenance_model = _get_model("MaintenanceJob")
    if maintenance_model:
        open_maint = _safe_count(maintenance_model, is_completed=False)
        if open_maint > 0:
            alerts.append({
                "severity": "warning",
                "badge": "Fleet Maintenance",
                "title": f"{open_maint} Open Maintenance Job(s)",
                "detail": "Scheduled or active vehicle maintenance jobs pending completion.",
                "url": "/admin/warehouse/maintenancejob/",
            })

    shipment_model = _get_model("Shipment")
    if shipment_model:
        exceptions = _safe_count(shipment_model, status="exception")
        if exceptions > 0:
            alerts.append({
                "severity": "danger",
                "badge": "Shipment Exception",
                "title": f"{exceptions} Shipment(s) Flagged",
                "detail": "Outbound or inbound shipments currently in exception status.",
                "url": "/admin/warehouse/shipment/",
            })

    damage_model = _get_model("DamageReport")
    if damage_model:
        open_damage = _safe_count(damage_model, status__in=["reported", "investigating"])
        if open_damage > 0:
            alerts.append({
                "severity": "danger",
                "badge": "Damage Report",
                "title": f"{open_damage} Unresolved Damage Report(s)",
                "detail": "Reported warehouse or transit damages awaiting investigation.",
                "url": "/admin/warehouse/damagereport/",
            })

    complaint_model = _get_model("CustomerComplaint")
    if complaint_model:
        open_complaints = _safe_count(complaint_model, status__in=["new", "under_review", "escalated"])
        if open_complaints > 0:
            alerts.append({
                "severity": "warning",
                "badge": "Customer Care",
                "title": f"{open_complaints} Active Customer Complaint(s)",
                "detail": "Complaints in new, under review, or escalated status.",
                "url": "/admin/warehouse/customercomplaint/",
            })

    sales_order_model = _get_model("SalesOrder")
    if sales_order_model:
        pending_so = _safe_count(sales_order_model, status__in=["draft", "confirmed", "processing"])
        if pending_so > 0:
            alerts.append({
                "severity": "info",
                "badge": "Fulfillment",
                "title": f"{pending_so} Pending Sales Order(s)",
                "detail": "Orders queued for picking, packing, or dispatch.",
                "url": "/admin/warehouse/salesorder/",
            })

    purchase_order_model = _get_model("PurchaseOrder")
    if purchase_order_model:
        pending_po = _safe_count(purchase_order_model, status__in=["draft", "submitted", "approved"])
        if pending_po > 0:
            alerts.append({
                "severity": "info",
                "badge": "Procurement",
                "title": f"{pending_po} Open Purchase Order(s)",
                "detail": "Inbound supplier orders awaiting receiving.",
                "url": "/admin/warehouse/purchaseorder/",
            })

    log_model = _get_model("SystemLog")
    if log_model:
        critical_logs = _safe_count(log_model, level__in=["error", "critical"])
        if critical_logs > 0:
            alerts.append({
                "severity": "danger",
                "badge": "System Log",
                "title": f"{critical_logs} Error/Critical Log(s)",
                "detail": "Recent system errors recorded in SystemLog.",
                "url": "/admin/warehouse/systemlog/",
            })

    notification_model = _get_model("Notification")
    if notification_model:
        unread = _safe_count(notification_model, is_read=False)
        if unread > 0:
            alerts.append({
                "severity": "primary",
                "badge": "Notifications",
                "title": f"{unread} Unread Notification(s)",
                "detail": "Operational notifications awaiting review.",
                "url": "/admin/warehouse/notification/",
            })

    if not alerts:
        if total_records == 0:
            alerts.append({
                "severity": "info",
                "badge": "Setup",
                "title": "Database Ready for Seeding",
                "detail": "All 76 WMS tables are migrated. Add records via Django Admin or seed_db.py.",
                "url": "/admin/",
            })
        else:
            alerts.append({
                "severity": "success",
                "badge": "Healthy",
                "title": "All Monitored Operations Normal",
                "detail": f"{total_records} total records active across warehouse tables with zero open exceptions.",
                "url": "/admin/",
            })

    return alerts


def _build_recent_activity(limit=12):
    """Collect recent records across key operational and fleet models with select_related()."""
    candidates = [
        ("StockMovement", "Inventory", "status", "primary", ("branch",)),
        ("SalesOrder", "Sales Order", "status", "warning", ("customer", "branch")),
        ("PurchaseOrder", "Purchase Order", "status", "success", ("supplier", "branch")),
        ("Shipment", "Shipment", "status", "info", ("customer", "branch")),
        ("TrackingEvent", "Tracking", "event_type", "secondary", ("branch",)),
        ("MaintenanceJob", "Maintenance", "job_type", "danger", ("vehicle",)),
        ("SystemLog", "System Log", "level", "dark", ("branch",)),
        ("Vehicle", "Fleet", "vehicle_type", "primary", ("vehicle_type",)),
        ("Trailer", "Trailer", "trailer_type", "secondary", ("vehicle",)),
        ("Product", "Catalog", "unit_of_measure", "success", ("category", "brand")),
        ("Branch", "Facility", "code", "info", ("company",)),
    ]

    records = []
    for model_name, category, badge_field, badge_color, rels in candidates:
        model = _get_model(model_name)
        if not model:
            continue
        try:
            order_field = "-created_at" if any(f.name == "created_at" for f in model._meta.fields) else "-id"
            qs = model.objects.select_related(*rels).order_by(order_field)[:5]
            for obj in qs:
                raw_badge = getattr(obj, badge_field, None)
                display_method = getattr(obj, f"get_{badge_field}_display", None)
                badge_text = display_method() if callable(display_method) else (str(raw_badge) if raw_badge else "Active")
                created_at = getattr(obj, "created_at", None)
                records.append({
                    "entity": model.__name__,
                    "category": category,
                    "label": str(obj),
                    "badge": badge_text,
                    "badge_color": badge_color,
                    "created_at": created_at,
                    "sort_ts": created_at.timestamp() if created_at else 0,
                    "admin_url": f"/admin/warehouse/{model._meta.model_name}/{obj.pk}/change/",
                })
        except (DatabaseError, FieldError, AttributeError, TypeError, ValueError):
            continue

    records.sort(key=lambda r: r["sort_ts"], reverse=True)
    return records[:limit]


def _build_chart_data(domain_groups):
    """Prepare JSON-serializable Chart.js payloads for domain and operations charts."""
    domain_labels = [g["title"] for g in domain_groups]
    domain_entity_counts = [g["entity_count"] for g in domain_groups]
    domain_record_counts = [g["total_records"] for g in domain_groups]

    # Secondary chart: live operational / fleet breakdown
    ops_labels = []
    ops_values = []
    sales_order_model = _get_model("SalesOrder")
    shipment_model = _get_model("Shipment")
    vehicle_model = _get_model("Vehicle")

    has_orders_or_shipments = (
        (_safe_count(sales_order_model) if sales_order_model else 0) > 0
        or (_safe_count(shipment_model) if shipment_model else 0) > 0
    )

    if has_orders_or_shipments and sales_order_model:
        ops_title = "Order & Fulfillment Status"
        for code, label in [
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("processing", "Processing"),
            ("shipped", "Shipped"),
            ("delivered", "Delivered"),
            ("cancelled", "Cancelled"),
        ]:
            cnt = _safe_count(sales_order_model, status=code)
            if cnt > 0:
                ops_labels.append(label)
                ops_values.append(cnt)
    elif vehicle_model and _safe_count(vehicle_model) > 0:
        ops_title = "Fleet Composition by Vehicle Type"
        vt_model = _get_model("VehicleType")
        if vt_model:
            try:
                for vt in vt_model.objects.all():
                    cnt = _safe_count(vehicle_model, vehicle_type=vt)
                    if cnt > 0:
                        ops_labels.append(vt.name)
                        ops_values.append(cnt)
            except (DatabaseError, FieldError, AttributeError):
                pass
        if not ops_labels:
            ops_labels = ["Active Vehicles", "Inactive Vehicles"]
            ops_values = [
                _safe_count(vehicle_model, is_active=True),
                _safe_count(vehicle_model, is_active=False),
            ]
    else:
        ops_title = "Schema Distribution (Tables)"
        ops_labels = domain_labels
        ops_values = domain_entity_counts

    return {
        "domain": {
            "labels": domain_labels,
            "entity_counts": domain_entity_counts,
            "record_counts": domain_record_counts,
        },
        "operations": {
            "title": ops_title,
            "labels": ops_labels,
            "values": ops_values,
        },
    }


def _run_readonly_sql(sql_text, max_rows=25):
    """Execute a read-only SELECT query against db.sqlite3 and return columns + rows."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql_text)
            columns = [col[0] for col in (cursor.description or [])]
            rows = cursor.fetchmany(max_rows)
            return columns, [list(r) for r in rows], None
    except DatabaseError as exc:
        return [], [], str(exc)


def _build_live_sql_reports():
    """Load the 6 SQLite views and 10 R#4 DQL queries and execute them live."""
    reports = []

    view_specs = [
        ("view_inventory_summary", "View: Inventory Summary", "SELECT * FROM inventory_summary ORDER BY current_stock DESC;"),
        ("view_shipment_status", "View: Shipment Status", "SELECT * FROM shipment_status ORDER BY shipment_id;"),
        ("view_low_stock", "View: Low Stock Alerts", "SELECT * FROM v_low_stock_alerts ORDER BY on_hand_qty ASC;"),
        ("view_bin_util", "View: Warehouse Bin Utilization", "SELECT * FROM v_warehouse_bin_utilization ORDER BY utilization_pct DESC;"),
        ("view_supplier_score", "View: Supplier Fulfillment Scorecard", "SELECT * FROM v_supplier_fulfillment_scorecard ORDER BY total_spend DESC;"),
        ("view_fleet_maint", "View: Fleet Maintenance Status", "SELECT * FROM v_fleet_maintenance_status ORDER BY total_maintenance_cost DESC;"),
    ]
    for rid, title, sql_text in view_specs:
        cols, rows, err = _run_readonly_sql(sql_text)
        reports.append({
            "id": rid,
            "kind": "SQL View",
            "title": title,
            "sql": sql_text,
            "columns": cols,
            "rows": rows,
            "row_count": len(rows),
            "error": err,
        })

    queries_path = Path(settings.BASE_DIR) / "sql" / "queries.sql"
    if queries_path.exists():
        raw_sql = queries_path.read_text(encoding="utf-8")
        stmts = [
            s.strip()
            for s in raw_sql.split(";")
            if s.strip() and not all(ln.strip().startswith("--") or not ln.strip() for ln in s.strip().splitlines())
        ]
        for idx, stmt in enumerate(stmts, start=1):
            first_comment = next(
                (ln.strip().lstrip("-").strip() for ln in stmt.splitlines() if ln.strip().startswith("--")),
                f"R#4 Query #{idx}",
            )
            cols, rows, err = _run_readonly_sql(stmt)
            reports.append({
                "id": f"r4_q{idx}",
                "kind": f"R4 DQL Q{idx}",
                "title": first_comment,
                "sql": stmt + ";",
                "columns": cols,
                "rows": rows,
                "row_count": len(rows),
                "error": err,
            })

    return reports


def home(request):
    """Render the modern Warehouse & Logistics Management System (WMS) dashboard."""
    domain_groups, entities, total_entities, total_records = _build_entity_catalog()

    product_model = _get_model("Product")
    lot_model = _get_model("LotBatch")
    branch_model = _get_model("Branch")
    location_model = _get_model("StorageLocation")
    sales_order_model = _get_model("SalesOrder")
    purchase_order_model = _get_model("PurchaseOrder")
    shipment_model = _get_model("Shipment")
    vehicle_model = _get_model("Vehicle")

    total_products = _safe_count(product_model) if product_model else 0
    total_lots = _safe_count(lot_model) if lot_model else 0
    total_branches = _safe_count(branch_model) if branch_model else 0
    total_locations = _safe_count(location_model) if location_model else 0
    sales_orders = _safe_count(sales_order_model) if sales_order_model else 0
    purchase_orders = _safe_count(purchase_order_model) if purchase_order_model else 0
    total_shipments = _safe_count(shipment_model) if shipment_model else 0
    total_vehicles = _safe_count(vehicle_model) if vehicle_model else 0
    active_vehicles = _safe_count(vehicle_model, is_active=True) if vehicle_model else 0
    populated_entities = sum(1 for e in entities if e["count"] > 0)

    context = {
        "total_entities": total_entities,
        "populated_entities": populated_entities,
        "total_records": total_records,
        "total_products": total_products,
        "total_lots": total_lots,
        "total_branches": total_branches,
        "total_locations": total_locations,
        "total_orders": sales_orders + purchase_orders,
        "sales_orders": sales_orders,
        "purchase_orders": purchase_orders,
        "total_shipments": total_shipments,
        "total_vehicles": total_vehicles,
        "active_vehicles": active_vehicles,
        "domain_groups": domain_groups,
        "entities": entities,
        "alerts": _build_operational_alerts(total_records),
        "recent_activity": _build_recent_activity(limit=12),
        "chart_data": _build_chart_data(domain_groups),
        "sql_reports": _build_live_sql_reports(),
    }

    return render(request, "home.html", context)
