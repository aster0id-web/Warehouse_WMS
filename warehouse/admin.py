from django.contrib import admin
from .models import (
    # Core Auth
    Role, Permission, UserProfile,
    # Organization
    Company, Branch, Department,
    # HR
    Employee, Shift, EmployeeSchedule, AttendanceRecord, LeaveRequest,
    # Customers & Suppliers
    Customer, Supplier,
    # Vehicles
    VehicleType, Vehicle, Trailer, Route, RouteStop, Trip, DriverAssignment,
    FuelRecord, MaintenanceJob,
    # Products
    ProductCategory, Brand, ProductVariant, Product, LotBatch,
    # Storage
    WarehouseZone, Aisle, Rack, Shelf, StorageLocation,
    # Inventory
    InventoryCount, InventoryCountLine, StockMovement, StockMovementLine,
    Reservation, ReservationLine, InventoryAdjustment, AdjustmentLine,
    Replenishment, ReplenishmentLine,
    # Orders
    PurchaseOrder, PurchaseOrderLine, SalesOrder, SalesOrderLine,
    PickingTask, PickingTaskLine, PackingTask, PackingTaskLine,
    LoadingTask, LoadingTaskLine, DeliveryNote, DeliveryNoteLine,
    # Shipments
    Shipment, ShipmentLine,
    # Returns/Complaints
    ReturnRequest, ReturnLine, DamageReport, DamageLine,
    Warranty, CustomerComplaint,
    # Finance
    Invoice, InvoiceLine, Payment, TaxRate,
    # Tracking
    TrackingEvent, QualityInspection, InspectionLine, Audit,
    Notification, Announcement,
    # HR extended
    Tag, ProductTag, SystemSetting, SystemLog,
)


# =============================================================================
# TabularInlines for Line-Item Models
# =============================================================================

class SalesOrderLineInline(admin.TabularInline):
    model = SalesOrderLine
    extra = 1


class PurchaseOrderLineInline(admin.TabularInline):
    model = PurchaseOrderLine
    extra = 1


class InvoiceLineInline(admin.TabularInline):
    model = InvoiceLine
    extra = 1


class ShipmentLineInline(admin.TabularInline):
    model = ShipmentLine
    extra = 1


class StockMovementLineInline(admin.TabularInline):
    model = StockMovementLine
    extra = 1


class ReturnLineInline(admin.TabularInline):
    model = ReturnLine
    extra = 1


# =============================================================================
# Custom ModelAdmin Classes for Core Operational Models
# =============================================================================

@admin.register(SalesOrder)
class SalesOrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'customer', 'branch', 'status', 'order_date', 'total_amount')
    list_filter = ('status', 'branch', 'order_date')
    search_fields = ('order_number', 'customer__name', 'customer__code')
    inlines = [SalesOrderLineInline]


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ('po_number', 'supplier', 'branch', 'status', 'order_date', 'total_amount')
    list_filter = ('status', 'branch', 'order_date')
    search_fields = ('po_number', 'supplier__name', 'supplier__code')
    inlines = [PurchaseOrderLineInline]


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('invoice_id', 'invoice_type', 'status', 'issue_date', 'due_date', 'total_amount', 'branch')
    list_filter = ('status', 'invoice_type', 'branch')
    search_fields = ('invoice_id', 'sales_order__order_number', 'purchase_order__po_number')
    inlines = [InvoiceLineInline]


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ('shipment_id', 'customer', 'branch', 'shipment_type', 'status', 'total_weight')
    list_filter = ('status', 'shipment_type', 'branch')
    search_fields = ('shipment_id', 'customer__name')
    inlines = [ShipmentLineInline]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('sku', 'name', 'category', 'brand', 'reorder_point', 'max_stock_level', 'is_active')
    list_filter = ('category', 'brand', 'is_active')
    search_fields = ('sku', 'name')


@admin.register(StorageLocation)
class StorageLocationAdmin(admin.ModelAdmin):
    list_display = ('code', 'zone', 'aisle', 'rack', 'shelf', 'is_active')
    list_filter = ('zone', 'is_active')
    search_fields = ('code', 'zone__name')


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ('reference_number', 'movement_type', 'status', 'branch', 'created_at')
    list_filter = ('movement_type', 'status', 'branch')
    search_fields = ('reference_number',)
    inlines = [StockMovementLineInline]


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('license_plate', 'vehicle_type', 'brand', 'model', 'year', 'is_active')
    list_filter = ('vehicle_type', 'is_active')
    search_fields = ('license_plate', 'vin', 'registration_number', 'brand', 'model')


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('user_profile', 'branch', 'department', 'position', 'employment_type', 'is_active')
    list_filter = ('branch', 'department', 'employment_type', 'is_active')
    search_fields = ('user_profile__employee_id', 'user_profile__user__username', 'position')


@admin.register(ReturnRequest)
class ReturnRequestAdmin(admin.ModelAdmin):
    list_display = ('return_id', 'customer', 'branch', 'status', 'return_date')
    list_filter = ('status', 'branch', 'return_date')
    search_fields = ('return_id', 'customer__name')
    inlines = [ReturnLineInline]


# =============================================================================
# Remaining Supporting Models
# =============================================================================

for _model in [
    Role, Permission, UserProfile,
    Company, Branch, Department,
    Shift, EmployeeSchedule, AttendanceRecord, LeaveRequest,
    Customer, Supplier,
    VehicleType, Trailer, Route, RouteStop, Trip, DriverAssignment,
    FuelRecord, MaintenanceJob,
    ProductCategory, Brand, ProductVariant, LotBatch,
    WarehouseZone, Aisle, Rack, Shelf,
    InventoryCount, InventoryCountLine, StockMovementLine,
    Reservation, ReservationLine, InventoryAdjustment, AdjustmentLine,
    Replenishment, ReplenishmentLine,
    PurchaseOrderLine, SalesOrderLine,
    PickingTask, PickingTaskLine, PackingTask, PackingTaskLine,
    LoadingTask, LoadingTaskLine, DeliveryNote, DeliveryNoteLine,
    ShipmentLine,
    ReturnLine, DamageReport, DamageLine, Warranty, CustomerComplaint,
    InvoiceLine, Payment, TaxRate,
    TrackingEvent, QualityInspection, InspectionLine, Audit,
    Notification, Announcement,
    Tag, ProductTag, SystemSetting, SystemLog,
]:
    admin.site.register(_model)

# WMS Admin Branding
admin.site.site_header = "WMS Control Tower — Admin"
admin.site.site_title = "WMS Admin Portal"
admin.site.index_title = "Enterprise Warehouse & Logistics Administration (76 Models)"
