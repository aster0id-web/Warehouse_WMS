"""
Warehouse & Logistics Management System - Django Models
60+ entities covering warehouse operations, logistics, finance, HR, and more.
"""

from django.db import models
from django.db.models import F, Q
from django.contrib.auth.models import User


# ============================================================
# CORE AUTHENTICATION & ACCESS CONTROL
# ============================================================

class Role(models.Model):
    """User roles for access control."""
    name = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200, blank=True)
    permissions = models.ManyToManyField('Permission', blank=True, related_name='roles')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'roles'
        ordering = ['name']
        indexes = [
            models.Index(fields=['created_at'], name='idx_roles_created_at'),
        ]

    def __str__(self):
        return self.name


class Permission(models.Model):
    """Specific permissions for roles."""
    name = models.CharField(max_length=100, unique=True)
    codename = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200, blank=True)
    content_type = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = 'permissions'
        ordering = ['codename']

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    """Extended user profile for employees/drivers."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, unique=True)
    role = models.ManyToManyField(Role, blank=True)
    employee_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_profiles'
        ordering = ['user__username']
        indexes = [
            models.Index(fields=['created_at'], name='idx_user_profiles_created_at'),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.employee_id or 'no ID'}"


# ============================================================
# COMPANIES, BRANCHES & ORGANIZATION
# ============================================================

class Company(models.Model):
    """Companies/organizations in the system."""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.CharField(max_length=500, blank=True)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(max_length=100, blank=True)
    website = models.URLField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'companies'
        ordering = ['name']
        indexes = [
            models.Index(fields=['code'], name='idx_companies_code'),
            models.Index(fields=['created_at'], name='idx_companies_created_at'),
        ]

    def __str__(self):
        return self.name


class Branch(models.Model):
    """Warehouse branches/companies."""
    name = models.CharField(max_length=100)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='branches')
    code = models.CharField(max_length=20)
    address = models.TextField()
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'branches'
        ordering = ['name', 'company']
        unique_together = [['name', 'company']]
        indexes = [
            models.Index(fields=['code'], name='idx_branches_code'),
            models.Index(fields=['created_at'], name='idx_branches_created_at'),
        ]

    def __str__(self):
        return f"{self.name} ({self.company.name})"


class Department(models.Model):
    """Departments within branches."""
    name = models.CharField(max_length=100)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='departments')
    code = models.CharField(max_length=20)
    description = models.CharField(max_length=500, blank=True)
    head = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='headed_departments')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'departments'
        ordering = ['name']
        unique_together = [['name', 'branch']]
        indexes = [
            models.Index(fields=['code'], name='idx_departments_code'),
            models.Index(fields=['created_at'], name='idx_departments_created_at'),
        ]

    def __str__(self):
        return f"{self.name} ({self.branch.name})"


# ============================================================
# EMPLOYEES & HR
# ============================================================

class Employee(models.Model):
    """Employees working at branches."""
    user_profile = models.OneToOneField(UserProfile, on_delete=models.CASCADE, related_name='employee')
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='employees')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name='employees')
    position = models.CharField(max_length=100, blank=True)
    employment_type = models.CharField(
        max_length=20,
        choices=[
            ('full_time', 'Full-time'),
            ('part_time', 'Part-time'),
            ('contract', 'Contract'),
            ('temporary', 'Temporary'),
        ],
        default='full_time'
    )
    hire_date = models.DateField()
    termination_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'employees'
        ordering = ['user_profile__user__last_name', 'user_profile__user__first_name']
        indexes = [
            models.Index(fields=['created_at'], name='idx_employees_created_at'),
        ]

    def __str__(self):
        name = self.user_profile.user.get_full_name() or self.user_profile.user.username
        return f"{name} - {self.position}"

    @property
    def is_terminated(self):
        return self.termination_date is not None


class Shift(models.Model):
    """Work shifts."""
    name = models.CharField(max_length=50, unique=True)
    start_time = models.TimeField()
    end_time = models.TimeField()
    description = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'shifts'
        ordering = ['start_time']
        indexes = [
            models.Index(fields=['created_at'], name='idx_shifts_created_at'),
        ]

    def __str__(self):
        return f"{self.name} ({self.start_time.strftime('%H:%M')} - {self.end_time.strftime('%H:%M')})"


class EmployeeSchedule(models.Model):
    """Employee shift schedules."""
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='schedules')
    shift = models.ForeignKey(Shift, on_delete=models.CASCADE)
    date = models.DateField()
    is_working = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'employee_schedules'
        ordering = ['employee', 'date']
        indexes = [
            models.Index(fields=['created_at'], name='idx_employee_sched_created_at'),
        ]
        constraints = [
            models.UniqueConstraint(fields=['employee', 'shift', 'date'], name='uq_employee_schedule_emp_shift_date'),
        ]

    def __str__(self):
        if self.is_working:
            status = 'Working'
        else:
            status = 'Off'
        return f"{self.employee} - {self.date} ({status})"


# ============================================================
# CUSTOMERS & SUPPLIERS
# ============================================================

class Customer(models.Model):
    """Customer companies."""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.CharField(max_length=500, blank=True)
    address = models.TextField()
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(max_length=100, blank=True)
    tax_id = models.CharField(max_length=50, unique=True, blank=True)
    credit_limit = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    payment_terms = models.CharField(max_length=50, default='Net 30')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'customers'
        ordering = ['name']
        indexes = [
            models.Index(fields=['code'], name='idx_customers_code'),
            models.Index(fields=['created_at'], name='idx_customers_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(credit_limit__gte=0), name='chk_customers_credit_limit_gte0'),
        ]

    def __str__(self):
        return self.name


class Supplier(models.Model):
    """Supplier companies."""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.CharField(max_length=500, blank=True)
    address = models.TextField()
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(max_length=100, blank=True)
    tax_id = models.CharField(max_length=50, unique=True, blank=True)
    contact_person = models.CharField(max_length=100, blank=True)
    payment_terms = models.CharField(max_length=50, default='Net 30')
    credit_limit = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'suppliers'
        ordering = ['name']
        indexes = [
            models.Index(fields=['code'], name='idx_suppliers_code'),
            models.Index(fields=['created_at'], name='idx_suppliers_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(credit_limit__gte=0), name='chk_suppliers_credit_limit_gte0'),
        ]

    def __str__(self):
        return self.name


# ============================================================
# VEHICLES, TRAILERS & ROUTES
# ============================================================

class VehicleType(models.Model):
    """Types of vehicles (truck, van, trailer, etc.)."""
    name = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200, blank=True)
    max_load_capacity = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'vehicle_types'
        ordering = ['name']
        indexes = [
            models.Index(fields=['created_at'], name='idx_vehicle_types_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(max_load_capacity__isnull=True) | Q(max_load_capacity__gt=0), name='chk_vehicle_types_max_load_capacity_gt0'),
        ]

    def __str__(self):
        return self.name


class Vehicle(models.Model):
    """Vehicles in the fleet."""
    vehicle_type = models.ForeignKey(VehicleType, on_delete=models.CASCADE, related_name='vehicles')
    license_plate = models.CharField(max_length=20, unique=True)
    brand = models.CharField(max_length=100, blank=True)
    model = models.CharField(max_length=100, blank=True)
    year = models.IntegerField(null=True, blank=True)
    color = models.CharField(max_length=30, blank=True)
    vin = models.CharField(max_length=50, unique=True, blank=True)
    registration_number = models.CharField(max_length=50, unique=True, blank=True)
    is_active = models.BooleanField(default=True)
    purchased_date = models.DateField(null=True, blank=True)
    purchase_cost = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'vehicles'
        ordering = ['license_plate']
        indexes = [
            models.Index(fields=['created_at'], name='idx_vehicles_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(purchase_cost__isnull=True) | Q(purchase_cost__gte=0), name='chk_vehicles_purchase_cost_gte0'),
        ]

    def __str__(self):
        return f"{self.license_plate} - {self.brand} {self.model}"


class Trailer(models.Model):
    """Trailers attached to vehicles."""
    vehicle = models.OneToOneField(Vehicle, on_delete=models.CASCADE, related_name='trailer')
    trailer_type = models.CharField(max_length=50, blank=True)
    length_feet = models.IntegerField(null=True, blank=True)
    capacity_pallets = models.IntegerField(null=True, blank=True)
    serial_number = models.CharField(max_length=50, unique=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'trailers'
        ordering = ['serial_number']
        indexes = [
            models.Index(fields=['created_at'], name='idx_trailers_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(length_feet__isnull=True) | Q(length_feet__gt=0), name='chk_trailers_length_feet_gt0'),
            models.CheckConstraint(condition=Q(capacity_pallets__isnull=True) | Q(capacity_pallets__gt=0), name='chk_trailers_capacity_pallets_gt0'),
        ]

    def __str__(self):
        return f"Trailer {self.serial_number}"


class Route(models.Model):
    """Delivery routes."""
    name = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=500, blank=True)
    origin_branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='origin_routes')
    destination_branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='dest_routes')
    distance_km = models.DecimalField(max_digits=8, decimal_places=2)
    estimated_duration_min = models.IntegerField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'routes'
        ordering = ['name']
        indexes = [
            models.Index(fields=['created_at'], name='idx_routes_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(distance_km__gt=0), name='chk_routes_distance_km_gt0'),
            models.CheckConstraint(condition=Q(estimated_duration_min__gt=0), name='chk_routes_estimated_duration_min_gt0'),
        ]

    def __str__(self):
        return f"{self.name} ({self.origin_branch.name} -> {self.destination_branch.name})"


class RouteStop(models.Model):
    """Stops along a route."""
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='stops')
    stop_name = models.CharField(max_length=100)
    address = models.TextField()
    sequence = models.IntegerField()
    is_required = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'route_stops'
        ordering = ['route', 'sequence']
        unique_together = [['route', 'sequence']]
        indexes = [
            models.Index(fields=['created_at'], name='idx_route_stops_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(sequence__gt=0), name='chk_route_stops_sequence_gt0'),
        ]

    def __str__(self):
        return f"{self.route.name} - Stop {self.sequence}: {self.stop_name}"


# ============================================================
# TRIPS & DRIVER ASSIGNMENTS
# ============================================================

class Trip(models.Model):
    """Transport trips/journeys."""
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='trips')
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='trips')
    driver = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='trips')
    trailer = models.ForeignKey(Trailer, on_delete=models.SET_NULL, null=True, blank=True)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ('planned', 'Planned'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('delayed', 'Delayed'),
            ('cancelled', 'Cancelled'),
        ],
        default='planned'
    )
    actual_distance_km = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    fuel_used_liters = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    fuel_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'trips'
        ordering = ['-departure_time']
        indexes = [
            models.Index(fields=['status'], name='idx_trips_status'),
            models.Index(fields=['created_at'], name='idx_trips_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(fuel_cost__isnull=True) | Q(fuel_cost__gte=0), name='chk_trips_fuel_cost_gte0'),
        ]

    def __str__(self):
        return f"Trip {self.id} - {self.vehicle.license_plate} ({self.status})"


class DriverAssignment(models.Model):
    """Driver assignments for trips."""
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='assignments')
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='assignments')
    assigned_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ('assigned', 'Assigned'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
        ],
        default='assigned'
    )

    class Meta:
        db_table = 'driver_assignments'
        indexes = [
            models.Index(fields=['status'], name='idx_driver_assignm_status'),
        ]
        constraints = [
            models.UniqueConstraint(fields=['employee', 'trip'], name='uq_driver_assignment_emp_trip'),
        ]

    def __str__(self):
        return f"{self.employee} assigned to Trip {self.trip.id}"


# ============================================================
# FUEL RECORDS & MAINTENANCE
# ============================================================

class FuelRecord(models.Model):
    """Fuel consumption records."""
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='fuel_records')
    liters = models.DecimalField(max_digits=8, decimal_places=2)
    cost = models.DecimalField(max_digits=10, decimal_places=2)
    price_per_liter = models.DecimalField(max_digits=6, decimal_places=2)
    date_recorded = models.DateTimeField(auto_now_add=True)
    station_name = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'fuel_records'
        ordering = ['-date_recorded']
        constraints = [
            models.CheckConstraint(condition=Q(cost__gte=0), name='chk_fuel_records_cost_gte0'),
            models.CheckConstraint(condition=Q(price_per_liter__gte=0), name='chk_fuel_records_price_per_liter_gte0'),
        ]

    def __str__(self):
        return f"Fuel {self.liters}L - {self.trip.vehicle.license_plate}"


class MaintenanceJob(models.Model):
    """Vehicle maintenance jobs."""
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='maintenance_jobs')
    description = models.CharField(max_length=500)
    job_type = models.CharField(
        max_length=50,
        choices=[
            ('preventive', 'Preventive'),
            ('repair', 'Repair'),
            ('inspection', 'Inspection'),
            ('service', 'Service'),
        ],
        default='preventive'
    )
    scheduled_date = models.DateField()
    completed_date = models.DateField(null=True, blank=True)
    cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    mileage_at_service = models.IntegerField(null=True, blank=True)
    mechanic = models.CharField(max_length=100, blank=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'maintenance_jobs'
        ordering = ['-scheduled_date']
        indexes = [
            models.Index(fields=['scheduled_date'], name='idx_maintenance_jo_scheduled_'),
            models.Index(fields=['created_at'], name='idx_maintenance_jo_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(cost__isnull=True) | Q(cost__gte=0), name='chk_maintenance_jobs_cost_gte0'),
        ]

    def __str__(self):
        return f"Maintenance: {self.description[:50]} - {self.vehicle.license_plate}"


# ============================================================
# PRODUCT CATEGORIES, BRANDS & VARIANTS
# ============================================================

class ProductCategory(models.Model):
    """Product categories for classification."""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True, blank=True)
    description = models.CharField(max_length=500, blank=True)
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='subcategories')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'product_categories'
        ordering = ['name']
        indexes = [
            models.Index(fields=['code'], name='idx_product_catego_code'),
            models.Index(fields=['created_at'], name='idx_product_catego_created_at'),
        ]

    def __str__(self):
        if self.parent:
            return f"{self.parent} > {self.name}"
        return self.name


class Brand(models.Model):
    """Product brands."""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True, blank=True)
    country_of_origin = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'brands'
        ordering = ['name']
        indexes = [
            models.Index(fields=['code'], name='idx_brands_code'),
            models.Index(fields=['created_at'], name='idx_brands_created_at'),
        ]

    def __str__(self):
        return self.name


class ProductVariant(models.Model):
    """Product variants (sizes, colors, etc.)."""
    product = models.ForeignKey('Product', on_delete=models.CASCADE, related_name='variants', null=True, blank=True)
    name = models.CharField(max_length=100)
    sku_suffix = models.CharField(max_length=20, unique=True, blank=True)
    attributes = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'product_variants'
        ordering = ['name']
        indexes = [
            models.Index(fields=['created_at'], name='idx_product_varian_created_at'),
        ]

    def __str__(self):
        return self.name


# ============================================================
# PRODUCTS & INVENTORY ITEMS
# ============================================================

class Product(models.Model):
    """Products carried in inventory."""
    sku = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    category = models.ForeignKey(ProductCategory, on_delete=models.CASCADE, related_name='products')
    unit_of_measure = models.CharField(
        max_length=20,
        choices=[
            ('each', 'Each'),
            ('kg', 'Kilogram'),
            ('m', 'Meter'),
            ('l', 'Liter'),
            ('box', 'Box'),
            ('pallet', 'Pallet'),
            ('case', 'Case'),
        ],
        default='each'
    )
    weight_per_unit = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True)
    length_cm = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    width_cm = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    height_cm = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    reorder_point = models.IntegerField(default=10)
    max_stock_level = models.IntegerField(default=500)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'products'
        ordering = ['name']
        indexes = [
            models.Index(fields=['sku'], name='idx_products_sku'),
            models.Index(fields=['created_at'], name='idx_products_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(weight_per_unit__isnull=True) | Q(weight_per_unit__gt=0), name='chk_products_weight_per_unit_gt0'),
            models.CheckConstraint(condition=Q(length_cm__isnull=True) | Q(length_cm__gte=0), name='chk_products_length_cm_gte0'),
            models.CheckConstraint(condition=Q(width_cm__isnull=True) | Q(width_cm__gte=0), name='chk_products_width_cm_gte0'),
            models.CheckConstraint(condition=Q(height_cm__isnull=True) | Q(height_cm__gte=0), name='chk_products_height_cm_gte0'),
            models.CheckConstraint(condition=Q(reorder_point__gte=0), name='chk_products_reorder_point_gte0'),
            models.CheckConstraint(condition=Q(max_stock_level__gte=0), name='chk_products_max_stock_level_gte0'),
            models.CheckConstraint(condition=Q(max_stock_level__gte=F('reorder_point')), name='chk_products_max_gte_reorder'),
        ]

    def __str__(self):
        return self.name


class LotBatch(models.Model):
    """Lots and batches for traceability."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='lots_batches')
    lot_number = models.CharField(max_length=50)
    batch_number = models.CharField(max_length=50)
    production_date = models.DateField()
    expiration_date = models.DateField(null=True, blank=True)
    quantity = models.IntegerField()
    country_of_origin = models.CharField(max_length=100, blank=True)
    received_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'lots_batches'
        unique_together = [['product', 'lot_number', 'batch_number']]
        indexes = [
            models.Index(fields=['expiration_date'], name='idx_lots_batches_expiration'),
            models.Index(fields=['created_at'], name='idx_lots_batches_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(quantity__gte=0), name='chk_lots_batches_quantity_gte0'),
        ]

    def __str__(self):
        return f"Lot {self.lot_number} Batch {self.batch_number} - {self.product.name}"


# ============================================================
# INVENTORY & STORAGE
# ============================================================

class WarehouseZone(models.Model):
    """Warehouse zones (receiving, storage, picking, etc.)."""
    name = models.CharField(max_length=100)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='zones')
    code = models.CharField(max_length=20)
    description = models.CharField(max_length=500, blank=True)
    area_sqm = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'warehouse_zones'
        ordering = ['name', 'branch']
        unique_together = [['name', 'branch']]
        indexes = [
            models.Index(fields=['code'], name='idx_warehouse_zone_code'),
            models.Index(fields=['created_at'], name='idx_warehouse_zone_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(area_sqm__isnull=True) | Q(area_sqm__gt=0), name='chk_warehouse_zones_area_sqm_gt0'),
        ]

    def __str__(self):
        return f"{self.name} ({self.branch.name})"


class Aisle(models.Model):
    """Aisles within warehouse zones."""
    zone = models.ForeignKey(WarehouseZone, on_delete=models.CASCADE, related_name='aisles')
    code = models.CharField(max_length=20)
    length_m = models.DecimalField(max_digits=5, decimal_places=2)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'aisles'
        ordering = ['zone', 'code']
        unique_together = [['zone', 'code']]
        indexes = [
            models.Index(fields=['code'], name='idx_aisles_code'),
            models.Index(fields=['created_at'], name='idx_aisles_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(length_m__gt=0), name='chk_aisles_length_m_gt0'),
        ]

    def __str__(self):
        return f"Aisle {self.code} ({self.zone.name})"


class Rack(models.Model):
    """Racks within aisles."""
    aisle = models.ForeignKey(Aisle, on_delete=models.CASCADE, related_name='racks')
    level = models.IntegerField()  # rack level/floor level
    position = models.CharField(max_length=20, blank=True)  # left, right, middle
    capacity_pallets = models.IntegerField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'racks'
        ordering = ['aisle', 'level']
        unique_together = [['aisle', 'level']]
        indexes = [
            models.Index(fields=['level'], name='idx_racks_level'),
            models.Index(fields=['created_at'], name='idx_racks_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(level__gt=0), name='chk_racks_level_gt0'),
            models.CheckConstraint(condition=Q(capacity_pallets__gt=0), name='chk_racks_capacity_pallets_gt0'),
        ]

    def __str__(self):
        return f"Rack L{self.level} ({self.aisle.code})"


class Shelf(models.Model):
    """Shelves within racks."""
    rack = models.ForeignKey(Rack, on_delete=models.CASCADE, related_name='shelves')
    level = models.IntegerField()  # shelf level within rack
    position = models.CharField(max_length=20, blank=True)  # front, back, left, right
    capacity_units = models.IntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'shelves'
        ordering = ['rack', 'level']
        unique_together = [['rack', 'level']]
        indexes = [
            models.Index(fields=['level'], name='idx_shelves_level'),
            models.Index(fields=['created_at'], name='idx_shelves_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(level__gt=0), name='chk_shelves_level_gt0'),
            models.CheckConstraint(condition=Q(capacity_units__gt=0), name='chk_shelves_capacity_units_gt0'),
        ]

    def __str__(self):
        return f"Shelf L{self.level} ({self.rack})"


class StorageLocation(models.Model):
    """Complete storage location (zone > aisle > rack > shelf)."""
    zone = models.ForeignKey(WarehouseZone, on_delete=models.CASCADE, related_name='storage_locations')
    aisle = models.ForeignKey(Aisle, on_delete=models.CASCADE, related_name='storage_locations')
    rack = models.ForeignKey(Rack, on_delete=models.CASCADE, related_name='storage_locations')
    shelf = models.ForeignKey(Shelf, on_delete=models.CASCADE, related_name='storage_locations')
    code = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'storage_locations'
        ordering = ['zone', 'aisle', 'rack', 'shelf']
        indexes = [
            models.Index(fields=['code'], name='idx_storage_locati_code'),
            models.Index(fields=['created_at'], name='idx_storage_locati_created_at'),
        ]

    def __str__(self):
        return f"Zone {self.zone.name} Aisle {self.aisle.code} Rack L{self.rack.level} Shelf L{self.shelf.level}"


# ============================================================
# INVENTORY MOVEMENTS
# ============================================================

class InventoryCount(models.Model):
    """Physical inventory counts."""
    name = models.CharField(max_length=100)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='inventory_counts')
    zone = models.ForeignKey(WarehouseZone, on_delete=models.SET_NULL, null=True, blank=True)
    count_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=[
            ('planned', 'Planned'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('verified', 'Verified'),
        ],
        default='planned'
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'inventory_counts'
        ordering = ['-count_date']
        indexes = [
            models.Index(fields=['count_date'], name='idx_inventory_coun_count_date'),
            models.Index(fields=['status'], name='idx_inventory_coun_status'),
            models.Index(fields=['created_at'], name='idx_inventory_coun_created_at'),
        ]

    def __str__(self):
        return f"Inventory Count: {self.name} ({self.count_date})"


class InventoryCountLine(models.Model):
    """Lines of inventory count."""
    count = models.ForeignKey(InventoryCount, on_delete=models.CASCADE, related_name='lines')
    storage_location = models.ForeignKey(StorageLocation, on_delete=models.CASCADE, related_name='count_lines')
    expected_quantity = models.IntegerField()
    actual_quantity = models.IntegerField()
    variance = models.IntegerField(null=True, blank=True)
    variance_percentage = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    notes = models.CharField(max_length=200, blank=True)
    checked_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        db_table = 'inventory_count_lines'
        unique_together = [['count', 'storage_location']]
        constraints = [
            models.CheckConstraint(condition=Q(expected_quantity__gte=0), name='chk_inventory_count_lines_expected_quantity_gte0'),
            models.CheckConstraint(condition=Q(actual_quantity__gte=0), name='chk_inventory_count_lines_actual_quantity_gte0'),
        ]

    def __str__(self):
        return f"{self.storage_location} - Expected: {self.expected_quantity}, Actual: {self.actual_quantity}"


class StockMovement(models.Model):
    """Inventory stock movements (in/out)."""
    MOVEMENT_TYPES = [
        ('receiving', 'Receiving'),
        ('issue', 'Issue'),
        ('transfer', 'Transfer'),
        ('adjustment', 'Adjustment'),
        ('return', 'Return'),
        ('damage', 'Damage'),
    ]

    reference_number = models.CharField(max_length=50, unique=True)
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES)
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
        ],
        default='pending'
    )
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='stock_movements')
    created_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'stock_movements'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['reference_number'], name='idx_stock_movement_reference_'),
            models.Index(fields=['status'], name='idx_stock_movement_status'),
            models.Index(fields=['created_at'], name='idx_stock_movement_created_at'),
        ]

    def __str__(self):
        return f"{self.reference_number} - {self.get_movement_type_display()}"


class StockMovementLine(models.Model):
    """Lines of stock movement."""
    movement = models.ForeignKey(StockMovement, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_lines')
    storage_location = models.ForeignKey(StorageLocation, on_delete=models.CASCADE, related_name='movement_lines')
    quantity = models.IntegerField()
    previous_quantity = models.IntegerField()
    new_quantity = models.IntegerField()
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    total_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    class Meta:
        db_table = 'stock_movement_lines'
        unique_together = [['movement', 'product', 'storage_location']]
        constraints = [
            models.CheckConstraint(condition=Q(quantity__gte=0), name='chk_stock_movement_lines_quantity_gte0'),
            models.CheckConstraint(condition=Q(previous_quantity__gte=0), name='chk_stock_movement_lines_previous_quantity_gte0'),
            models.CheckConstraint(condition=Q(new_quantity__gte=0), name='chk_stock_movement_lines_new_quantity_gte0'),
            models.CheckConstraint(condition=Q(unit_cost__isnull=True) | Q(unit_cost__gte=0), name='chk_stock_movement_lines_unit_cost_gte0'),
            models.CheckConstraint(condition=Q(total_value__isnull=True) | Q(total_value__gte=0), name='chk_stock_movement_lines_total_value_gte0'),
        ]

    def __str__(self):
        return f"{self.movement.reference_number} - {self.product.name}: {self.quantity}"


# ============================================================
# RESERVATIONS
# ============================================================

class Reservation(models.Model):
    """Inventory reservations for orders."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('picked', 'Picked'),
        ('cancelled', 'Cancelled'),
    ]

    reservation_id = models.CharField(max_length=50, unique=True)
    created_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'reservations'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_at'], name='idx_reservations_created_at'),
        ]

    def __str__(self):
        return f"Reservation {self.reservation_id}"


class ReservationLine(models.Model):
    """Lines of reservation."""
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reservation_lines')
    storage_location = models.ForeignKey(StorageLocation, on_delete=models.CASCADE, related_name='reservation_lines')
    quantity_reserved = models.IntegerField()
    quantity_allocated = models.IntegerField(default=0)
    order_ref = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = 'reservation_lines'
        unique_together = [['reservation', 'product', 'storage_location']]
        constraints = [
            models.CheckConstraint(condition=Q(quantity_reserved__gte=0), name='chk_reservation_lines_quantity_reserved_gte0'),
            models.CheckConstraint(condition=Q(quantity_allocated__gte=0), name='chk_reservation_lines_quantity_allocated_gte0'),
        ]

    def __str__(self):
        return f"{self.reservation.reservation_id} - {self.product.name}: {self.quantity_reserved} reserved"


# ============================================================
# ADJUSTMENTS
# ============================================================

class InventoryAdjustment(models.Model):
    """Inventory adjustments (count corrections, damage, etc.)."""
    ADJUSTMENT_TYPES = [
        ('count_correction', 'Count Correction'),
        ('damage', 'Damage'),
        ('theft', 'Theft'),
        ('loss', 'Loss'),
        ('quality', 'Quality'),
        ('specification', 'Specification Change'),
    ]

    adjustment_id = models.CharField(max_length=50, unique=True)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='adjustments')
    adjustment_type = models.CharField(max_length=30, choices=ADJUSTMENT_TYPES)
    reason = models.CharField(max_length=200)
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
        ],
        default='pending'
    )
    adjusted_by = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='inventory_adjustments_adjusted')
    approved_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='inventory_adjustments_approved')
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'inventory_adjustments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status'], name='idx_inventory_adju_status'),
            models.Index(fields=['created_at'], name='idx_inventory_adju_created_at'),
        ]

    def __str__(self):
        return f"Adjustment {self.adjustment_id} - {self.get_adjustment_type_display()}"


class AdjustmentLine(models.Model):
    """Lines of inventory adjustment."""
    adjustment = models.ForeignKey(InventoryAdjustment, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='adjustment_lines')
    storage_location = models.ForeignKey(StorageLocation, on_delete=models.CASCADE, related_name='adjustment_lines')
    old_quantity = models.IntegerField()
    new_quantity = models.IntegerField()
    reason_detail = models.CharField(max_length=200, blank=True)
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    class Meta:
        db_table = 'adjustment_lines'
        unique_together = [['adjustment', 'product', 'storage_location']]
        constraints = [
            models.CheckConstraint(condition=Q(old_quantity__gte=0), name='chk_adjustment_lines_old_quantity_gte0'),
            models.CheckConstraint(condition=Q(new_quantity__gte=0), name='chk_adjustment_lines_new_quantity_gte0'),
            models.CheckConstraint(condition=Q(unit_cost__isnull=True) | Q(unit_cost__gte=0), name='chk_adjustment_lines_unit_cost_gte0'),
        ]

    def __str__(self):
        return f"{self.adjustment.adjustment_id} - {self.product.name}: {self.old_quantity} -> {self.new_quantity}"


# ============================================================
# REPLENISHMENTS
# ============================================================

class Replenishment(models.Model):
    """Replenishment orders/restocking."""
    REPLENISHMENT_TYPES = [
        ('transfer', 'Transfer from another zone'),
        ('purchase', 'Purchase order restock'),
        ('return', 'Return from customer'),
        ('production', 'Production return'),
    ]

    replenishment_id = models.CharField(max_length=50, unique=True)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='replenishments')
    replenishment_type = models.CharField(max_length=20, choices=REPLENISHMENT_TYPES)
    status = models.CharField(
        max_length=20,
        choices=[
            ('planned', 'Planned'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
        ],
        default='planned'
    )
    created_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'replenishments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status'], name='idx_replenishments_status'),
            models.Index(fields=['created_at'], name='idx_replenishments_created_at'),
        ]

    def __str__(self):
        return f"Replenishment {self.replenishment_id} - {self.get_replenishment_type_display()}"


class ReplenishmentLine(models.Model):
    """Lines of replenishment."""
    replenishment = models.ForeignKey(Replenishment, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='replenishment_lines')
    storage_location = models.ForeignKey(StorageLocation, on_delete=models.CASCADE, related_name='replenishment_lines')
    quantity = models.IntegerField()
    reason = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'replenishment_lines'
        unique_together = [['replenishment', 'product', 'storage_location']]
        constraints = [
            models.CheckConstraint(condition=Q(quantity__gte=0), name='chk_replenishment_lines_quantity_gte0'),
        ]

    def __str__(self):
        return f"{self.replenishment.replenishment_id} - {self.product.name}: {self.quantity}"


# ============================================================
# PURCHASE ORDERS
# ============================================================

class PurchaseOrder(models.Model):
    """Purchase orders to suppliers."""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('partially_received', 'Partially Received'),
        ('received', 'Received'),
        ('cancelled', 'Cancelled'),
    ]

    po_number = models.CharField(max_length=50, unique=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='purchase_orders')
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='purchase_orders')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    order_date = models.DateField()
    expected_delivery = models.DateField(null=True, blank=True)
    delivered_date = models.DateField(null=True, blank=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'purchase_orders'
        ordering = ['-order_date']
        indexes = [
            models.Index(fields=['status'], name='idx_purchase_order_status'),
            models.Index(fields=['order_date'], name='idx_purchase_order_order_date'),
            models.Index(fields=['expected_delivery'], name='idx_purchase_order_expected_d'),
            models.Index(fields=['created_at'], name='idx_purchase_order_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(total_amount__gte=0), name='chk_purchase_orders_total_amount_gte0'),
            models.CheckConstraint(condition=Q(tax_amount__gte=0), name='chk_purchase_orders_tax_amount_gte0'),
        ]

    def __str__(self):
        return f"PO {self.po_number} - {self.supplier.name}"


class PurchaseOrderLine(models.Model):
    """Lines of purchase order."""
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='purchase_order_lines')
    quantity_ordered = models.IntegerField()
    quantity_received = models.IntegerField(default=0)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    expected_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'purchase_order_lines'
        unique_together = [['purchase_order', 'product']]
        constraints = [
            models.CheckConstraint(condition=Q(quantity_ordered__gte=0), name='chk_purchase_order_lines_quantity_ordered_gte0'),
            models.CheckConstraint(condition=Q(quantity_received__gte=0), name='chk_purchase_order_lines_quantity_received_gte0'),
            models.CheckConstraint(condition=Q(unit_price__gte=0), name='chk_purchase_order_lines_unit_price_gte0'),
            models.CheckConstraint(condition=Q(total_price__gte=0), name='chk_purchase_order_lines_total_price_gte0'),
        ]

    def __str__(self):
        return f"PO {self.po_number} - {self.product.name}: {self.quantity_ordered}"


# ============================================================
# SHIPMENTS & DELIVERIES
# ============================================================

class Shipment(models.Model):
    """Shipments to customers."""
    SHIPMENT_TYPES = [
        ('outbound', 'Outbound'),
        ('inbound', 'Inbound'),
        ('transfer', 'Transfer'),
    ]

    shipment_id = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='shipments')
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='shipments')
    shipment_type = models.CharField(max_length=20, choices=SHIPMENT_TYPES)
    status = models.CharField(
        max_length=20,
        choices=[
            ('planned', 'Planned'),
            ('shipped', 'Shipped'),
            ('in_transit', 'In Transit'),
            ('delivered', 'Delivered'),
            ('exception', 'Exception'),
            ('cancelled', 'Cancelled'),
        ],
        default='planned'
    )
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True, related_name='shipments')
    route = models.ForeignKey(Route, on_delete=models.SET_NULL, null=True, blank=True, related_name='shipments')
    scheduled_departure = models.DateTimeField(null=True, blank=True)
    actual_departure = models.DateTimeField(null=True, blank=True)
    scheduled_arrival = models.DateTimeField(null=True, blank=True)
    actual_arrival = models.DateTimeField(null=True, blank=True)
    total_weight = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    total_volume = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'shipments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['shipment_id'], name='idx_shipments_shipment_i'),
            models.Index(fields=['status'], name='idx_shipments_status'),
            models.Index(fields=['created_at'], name='idx_shipments_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(total_weight__isnull=True) | Q(total_weight__gt=0), name='chk_shipments_total_weight_gt0'),
            models.CheckConstraint(condition=Q(total_volume__isnull=True) | Q(total_volume__gt=0), name='chk_shipments_total_volume_gt0'),
        ]

    def __str__(self):
        return f"Shipment {self.shipment_id} - {self.customer.name} ({self.get_status_display()})"


class ShipmentLine(models.Model):
    """Lines of shipment."""
    shipment = models.ForeignKey(Shipment, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='shipment_lines')
    quantity = models.IntegerField()
    unit = models.CharField(max_length=20, blank=True)
    warehouse_location = models.ForeignKey(StorageLocation, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'shipment_lines'
        unique_together = [['shipment', 'product']]
        constraints = [
            models.CheckConstraint(condition=Q(quantity__gte=0), name='chk_shipment_lines_quantity_gte0'),
        ]

    def __str__(self):
        return f"{self.shipment.shipment_id} - {self.product.name}: {self.quantity}"


# ============================================================
# ORDERS (SALES)
# ============================================================

class SalesOrder(models.Model):
    """Sales orders from customers."""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('processing', 'Processing'),
        ('partially_shipped', 'Partially Shipped'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
        ('returned', 'Returned'),
    ]

    order_number = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='sales_orders')
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='sales_orders')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    order_date = models.DateField()
    expected_delivery = models.DateField(null=True, blank=True)
    delivered_date = models.DateTimeField(null=True, blank=True)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    payment_term = models.CharField(max_length=30, default='Net 30')
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'sales_orders'
        ordering = ['-order_date']
        indexes = [
            models.Index(fields=['order_number'], name='idx_sales_orders_order_numb'),
            models.Index(fields=['status'], name='idx_sales_orders_status'),
            models.Index(fields=['order_date'], name='idx_sales_orders_order_date'),
            models.Index(fields=['expected_delivery'], name='idx_sales_orders_expected_d'),
            models.Index(fields=['created_at'], name='idx_sales_orders_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(subtotal__gte=0), name='chk_sales_orders_subtotal_gte0'),
            models.CheckConstraint(condition=Q(tax_amount__gte=0), name='chk_sales_orders_tax_amount_gte0'),
            models.CheckConstraint(condition=Q(total_amount__gte=0), name='chk_sales_orders_total_amount_gte0'),
            models.CheckConstraint(condition=Q(discount_percent__gte=0), name='chk_sales_orders_discount_percent_gte0'),
            models.CheckConstraint(condition=Q(discount_percent__lte=100), name='chk_sales_orders_discount_pct_lte100'),
        ]

    def __str__(self):
        return f"SO {self.order_number} - {self.customer.name} ({self.get_status_display()})"


class SalesOrderLine(models.Model):
    """Lines of sales order."""
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='sales_order_lines')
    quantity = models.IntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    warehouse_location = models.ForeignKey(StorageLocation, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'sales_order_lines'
        unique_together = [['sales_order', 'product']]
        constraints = [
            models.CheckConstraint(condition=Q(quantity__gte=0), name='chk_sales_order_lines_quantity_gte0'),
            models.CheckConstraint(condition=Q(unit_price__gte=0), name='chk_sales_order_lines_unit_price_gte0'),
            models.CheckConstraint(condition=Q(total_price__gte=0), name='chk_sales_order_lines_total_price_gte0'),
        ]

    def __str__(self):
        return f"SO {self.sales_order.order_number} - {self.product.name}: {self.quantity}"


# ============================================================
# PICKING, PACKING & LOADING
# ============================================================

class PickingTask(models.Model):
    """Picking tasks for order fulfillment."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('picked', 'Picked'),
        ('cancelled', 'Cancelled'),
    ]

    task_id = models.CharField(max_length=50, unique=True)
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE, related_name='picking_tasks')
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='picking_tasks')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority = models.CharField(
        max_length=10,
        choices=[
            ('low', 'Low'),
            ('normal', 'Normal'),
            ('high', 'High'),
            ('urgent', 'Urgent'),
        ],
        default='normal'
    )
    created_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'picking_tasks'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status'], name='idx_picking_tasks_status'),
            models.Index(fields=['created_at'], name='idx_picking_tasks_created_at'),
        ]

    def __str__(self):
        return f"Pick Task {self.task_id} - SO {self.sales_order.order_number}"


class PickingTaskLine(models.Model):
    """Lines of picking task."""
    picking_task = models.ForeignKey(PickingTask, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='picking_task_lines')
    quantity_to_pick = models.IntegerField()
    quantity_picked = models.IntegerField(default=0)
    storage_location = models.ForeignKey(StorageLocation, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'picking_task_lines'
        unique_together = [['picking_task', 'product']]
        constraints = [
            models.CheckConstraint(condition=Q(quantity_to_pick__gte=0), name='chk_picking_task_lines_quantity_to_pick_gte0'),
            models.CheckConstraint(condition=Q(quantity_picked__gte=0), name='chk_picking_task_lines_quantity_picked_gte0'),
        ]

    def __str__(self):
        return f"{self.picking_task.task_id} - {self.product.name}: {self.quantity_to_pick} to pick"


class PackingTask(models.Model):
    """Packing tasks for shipments."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('packed', 'Packed'),
        ('cancelled', 'Cancelled'),
    ]

    task_id = models.CharField(max_length=50, unique=True)
    shipment = models.ForeignKey(Shipment, on_delete=models.CASCADE, related_name='packing_tasks')
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='packing_tasks')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'packing_tasks'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status'], name='idx_packing_tasks_status'),
            models.Index(fields=['created_at'], name='idx_packing_tasks_created_at'),
        ]

    def __str__(self):
        return f"Pack Task {self.task_id} - Shipment {self.shipment.shipment_id}"


class PackingTaskLine(models.Model):
    """Lines of packing task."""
    packing_task = models.ForeignKey(PackingTask, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='packing_task_lines')
    quantity_to_pack = models.IntegerField()
    quantity_packed = models.IntegerField(default=0)
    storage_location = models.ForeignKey(StorageLocation, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'packing_task_lines'
        unique_together = [['packing_task', 'product']]
        constraints = [
            models.CheckConstraint(condition=Q(quantity_to_pack__gte=0), name='chk_packing_task_lines_quantity_to_pack_gte0'),
            models.CheckConstraint(condition=Q(quantity_packed__gte=0), name='chk_packing_task_lines_quantity_packed_gte0'),
        ]

    def __str__(self):
        return f"{self.packing_task.task_id} - {self.product.name}: {self.quantity_to_pack} to pack"


class LoadingTask(models.Model):
    """Loading tasks for vehicle loading."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('loaded', 'Loaded'),
        ('cancelled', 'Cancelled'),
    ]

    task_id = models.CharField(max_length=50, unique=True)
    shipment = models.ForeignKey(Shipment, on_delete=models.CASCADE, related_name='loading_tasks')
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='loading_tasks')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'loading_tasks'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status'], name='idx_loading_tasks_status'),
            models.Index(fields=['created_at'], name='idx_loading_tasks_created_at'),
        ]

    def __str__(self):
        return f"Load Task {self.task_id} - Shipment {self.shipment.shipment_id}"


class LoadingTaskLine(models.Model):
    """Lines of loading task."""
    loading_task = models.ForeignKey(LoadingTask, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='loading_task_lines')
    quantity_to_load = models.IntegerField()
    quantity_loaded = models.IntegerField(default=0)
    storage_location = models.ForeignKey(StorageLocation, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'loading_task_lines'
        unique_together = [['loading_task', 'product']]
        constraints = [
            models.CheckConstraint(condition=Q(quantity_to_load__gte=0), name='chk_loading_task_lines_quantity_to_load_gte0'),
            models.CheckConstraint(condition=Q(quantity_loaded__gte=0), name='chk_loading_task_lines_quantity_loaded_gte0'),
        ]

    def __str__(self):
        return f"{self.loading_task.task_id} - {self.product.name}: {self.quantity_to_load} to load"


# ============================================================
# DELIVERY NOTES
# ============================================================

class DeliveryNote(models.Model):
    """Delivery notes for order completion."""
    delivery_note_id = models.CharField(max_length=50, unique=True)
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.CASCADE, related_name='delivery_notes')
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='delivery_notes')
    delivered_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    delivery_date = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('delivered', 'Delivered'),
            ('returned', 'Returned'),
        ],
        default='pending'
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'delivery_notes'
        ordering = ['-delivery_date']
        indexes = [
            models.Index(fields=['status'], name='idx_delivery_notes_status'),
            models.Index(fields=['created_at'], name='idx_delivery_notes_created_at'),
        ]

    def __str__(self):
        return f"DN {self.delivery_note_id} - {self.sales_order.order_number}"


class DeliveryNoteLine(models.Model):
    """Lines of delivery note."""
    delivery_note = models.ForeignKey(DeliveryNote, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='delivery_note_lines')
    quantity_delivered = models.IntegerField()
    quantity_ordered = models.IntegerField()
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'delivery_note_lines'
        unique_together = [['delivery_note', 'product']]
        constraints = [
            models.CheckConstraint(condition=Q(quantity_delivered__gte=0), name='chk_delivery_note_lines_quantity_delivered_gte0'),
            models.CheckConstraint(condition=Q(quantity_ordered__gte=0), name='chk_delivery_note_lines_quantity_ordered_gte0'),
        ]

    def __str__(self):
        return f"{self.delivery_note.delivery_note_id} - {self.product.name}: {self.quantity_delivered}"


# ============================================================
# ORDERS & RETURNS
# ============================================================

class ReturnRequest(models.Model):
    """Customer return requests."""
    RETURN_STATUS = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('rejected', 'Rejected'),
    ]

    return_id = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='return_requests')
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.SET_NULL, null=True, blank=True)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='return_requests')
    status = models.CharField(max_length=20, choices=RETURN_STATUS, default='pending')
    return_reason = models.CharField(max_length=200)
    return_date = models.DateField()
    processed_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'return_requests'
        ordering = ['-return_date']
        indexes = [
            models.Index(fields=['status'], name='idx_return_request_status'),
            models.Index(fields=['created_at'], name='idx_return_request_created_at'),
        ]

    def __str__(self):
        return f"Return {self.return_id} - {self.customer.name}"


class ReturnLine(models.Model):
    """Lines of return request."""
    return_request = models.ForeignKey(ReturnRequest, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='return_lines')
    quantity_returned = models.IntegerField()
    quantity_accepted = models.IntegerField(default=0)
    quantity_rejected = models.IntegerField(default=0)
    reason = models.CharField(max_length=200, blank=True)
    storage_location = models.ForeignKey(StorageLocation, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'return_lines'
        unique_together = [['return_request', 'product']]
        constraints = [
            models.CheckConstraint(condition=Q(quantity_returned__gte=0), name='chk_return_lines_quantity_returned_gte0'),
            models.CheckConstraint(condition=Q(quantity_accepted__gte=0), name='chk_return_lines_quantity_accepted_gte0'),
            models.CheckConstraint(condition=Q(quantity_rejected__gte=0), name='chk_return_lines_quantity_rejected_gte0'),
        ]

    def __str__(self):
        return f"{self.return_request.return_id} - {self.product.name}: {self.quantity_returned} returned"


class DamageReport(models.Model):
    """Damage reports for goods."""
    DAMAGE_STATUS = [
        ('reported', 'Reported'),
        ('investigating', 'Investigating'),
        ('approved', 'Approved'),
        ('processed', 'Processed'),
        ('closed', 'Closed'),
    ]

    damage_id = models.CharField(max_length=50, unique=True)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='damage_reports')
    reported_by = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    reported_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=DAMAGE_STATUS, default='reported')
    cause = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'damage_reports'
        ordering = ['-reported_at']
        indexes = [
            models.Index(fields=['status'], name='idx_damage_reports_status'),
        ]

    def __str__(self):
        return f"Damage {self.damage_id} - {self.cause[:50] if self.cause else 'unknown'}"


class DamageLine(models.Model):
    """Lines of damage report."""
    damage_report = models.ForeignKey(DamageReport, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='damage_lines')
    quantity_damaged = models.IntegerField()
    storage_location = models.ForeignKey(StorageLocation, on_delete=models.SET_NULL, null=True, blank=True)
    cause_detail = models.CharField(max_length=200, blank=True)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'damage_lines'
        unique_together = [['damage_report', 'product']]
        constraints = [
            models.CheckConstraint(condition=Q(quantity_damaged__gte=0), name='chk_damage_lines_quantity_damaged_gte0'),
        ]

    def __str__(self):
        return f"{self.damage_report.damage_id} - {self.product.name}: {self.quantity_damaged} damaged"


# ============================================================
# WARRANTIES & COMPLAINTS
# ============================================================

class Warranty(models.Model):
    """Product warranties."""
    warranty_id = models.CharField(max_length=50, unique=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='warranties')
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='warranties')
    purchase_date = models.DateField(null=True, blank=True)
    warranty_start = models.DateField()
    warranty_end = models.DateField()
    terms = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'warranties'
        ordering = ['-warranty_start']
        indexes = [
            models.Index(fields=['created_at'], name='idx_warranties_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(warranty_end__gte=F('warranty_start')), name='chk_warranties_end_gte_start'),
        ]

    def __str__(self):
        return f"Warranty {self.warranty_id} - {self.product.name}"


class CustomerComplaint(models.Model):
    """Customer complaints."""
    COMPLAINT_STATUS = [
        ('new', 'New'),
        ('under_review', 'Under Review'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
        ('escalated', 'Escalated'),
    ]

    complaint_id = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='complaints')
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='complaints')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    complaint_type = models.CharField(
        max_length=50,
        choices=[
            ('quality', 'Quality'),
            ('damage', 'Damage'),
            ('delivery', 'Delivery'),
            ('pricing', 'Pricing'),
            ('service', 'Service'),
            ('other', 'Other'),
        ]
    )
    status = models.CharField(max_length=20, choices=COMPLAINT_STATUS, default='new')
    description = models.TextField()
    resolved_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'customer_complaints'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status'], name='idx_customer_compl_status'),
            models.Index(fields=['created_at'], name='idx_customer_compl_created_at'),
        ]

    def __str__(self):
        return f"Complaint {self.complaint_id} - {self.customer.name}"


# ============================================================
# INVOICES & PAYMENTS
# ============================================================

class Invoice(models.Model):
    """Invoices for orders/payments."""
    INVOICE_TYPES = [
        ('sales', 'Sales Invoice'),
        ('purchase', 'Purchase Invoice'),
        ('credit', 'Credit Note'),
        ('debit', 'Debit Note'),
    ]

    invoice_id = models.CharField(max_length=50, unique=True)
    sales_order = models.ForeignKey(SalesOrder, on_delete=models.SET_NULL, null=True, blank=True)
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.SET_NULL, null=True, blank=True)
    invoice_type = models.CharField(max_length=20, choices=INVOICE_TYPES)
    issue_date = models.DateField()
    due_date = models.DateField()
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    status = models.CharField(
        max_length=20,
        choices=[
            ('unpaid', 'Unpaid'),
            ('partially_paid', 'Partially Paid'),
            ('paid', 'Paid'),
            ('overdue', 'Overdue'),
            ('cancelled', 'Cancelled'),
        ],
        default='unpaid'
    )
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='invoices')
    tax_rate = models.ForeignKey('TaxRate', on_delete=models.PROTECT, related_name='invoices', null=True, blank=True)
    created_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'invoices'
        ordering = ['-issue_date']
        indexes = [
            models.Index(fields=['invoice_id'], name='idx_invoices_invoice_id'),
            models.Index(fields=['status'], name='idx_invoices_status'),
            models.Index(fields=['created_at'], name='idx_invoices_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(total_amount__gte=0), name='chk_invoices_total_amount_gte0'),
            models.CheckConstraint(condition=Q(tax_amount__gte=0), name='chk_invoices_tax_amount_gte0'),
            models.CheckConstraint(condition=Q(due_date__gte=F('issue_date')), name='chk_invoices_due_gte_issue'),
        ]

    def __str__(self):
        return f"Invoice {self.invoice_id} - {self.get_invoice_type_display()} - {self.status}"


class InvoiceLine(models.Model):
    """Lines of invoice."""
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='lines')
    description = models.CharField(max_length=200)
    quantity = models.IntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        db_table = 'invoice_lines'
        unique_together = [['invoice', 'description']]
        constraints = [
            models.CheckConstraint(condition=Q(quantity__gte=0), name='chk_invoice_lines_quantity_gte0'),
            models.CheckConstraint(condition=Q(unit_price__gte=0), name='chk_invoice_lines_unit_price_gte0'),
            models.CheckConstraint(condition=Q(total_price__gte=0), name='chk_invoice_lines_total_price_gte0'),
        ]

    def __str__(self):
        return f"{self.invoice.invoice_id} - {self.description}: {self.quantity} x {self.unit_price}"


class Payment(models.Model):
    """Payment records."""
    PAYMENT_METHODS = [
        ('cash', 'Cash'),
        ('credit_card', 'Credit Card'),
        ('bank_transfer', 'Bank Transfer'),
        ('check', 'Check'),
        ('online', 'Online Payment'),
    ]

    payment_id = models.CharField(max_length=50, unique=True)
    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name='payments')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    transaction_id = models.CharField(max_length=100, unique=True, blank=True)
    payment_date = models.DateTimeField()
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='payments')
    recorded_by = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payments'
        ordering = ['-payment_date']
        indexes = [
            models.Index(fields=['payment_id'], name='idx_payments_payment_id'),
            models.Index(fields=['created_at'], name='idx_payments_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(amount__gte=0), name='chk_payments_amount_gte0'),
        ]

    def __str__(self):
        return f"Payment {self.payment_id} - {self.amount} - {self.get_payment_method_display()}"


# ============================================================
# TAXES & PRICING
# ============================================================

class TaxRate(models.Model):
    """Tax rates for different regions."""
    name = models.CharField(max_length=50)
    rate = models.DecimalField(max_digits=5, decimal_places=2)
    description = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'tax_rates'
        ordering = ['name']
        indexes = [
            models.Index(fields=['created_at'], name='idx_tax_rates_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(rate__gte=0), name='chk_tax_rates_rate_gte0'),
        ]

    def __str__(self):
        return f"{self.name}: {self.rate}%"


# ============================================================
# TRACKING EVENTS & LOGS
# ============================================================

class TrackingEvent(models.Model):
    """Tracking events for shipments and orders."""
    EVENT_TYPES = [
        ('scan', 'Scan'),
        ('departure', 'Departure'),
        ('arrival', 'Arrival'),
        ('transfer', 'Transfer'),
        ('exception', 'Exception'),
        ('delivery', 'Delivery'),
    ]

    tracking_number = models.CharField(max_length=50, unique=True)
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES)
    description = models.CharField(max_length=200)
    location = models.CharField(max_length=200, blank=True)
    occurred_at = models.DateTimeField()
    branch = models.ForeignKey(Branch, on_delete=models.SET_NULL, null=True, blank=True)
    related_entity_type = models.CharField(max_length=50, blank=True)
    related_entity_id = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'tracking_events'
        ordering = ['-occurred_at']
        indexes = [
            models.Index(fields=['tracking_number'], name='idx_tracking_event_tracking_n'),
            models.Index(fields=['created_at'], name='idx_tracking_event_created_at'),
        ]

    def __str__(self):
        return f"Track {self.tracking_number} - {self.get_event_type_display()} at {self.occurred_at}"


class SystemLog(models.Model):
    """System operation logs."""
    LOG_LEVELS = [
        ('debug', 'Debug'),
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('error', 'Error'),
        ('critical', 'Critical'),
    ]

    log_id = models.CharField(max_length=50, unique=True)
    level = models.CharField(max_length=20, choices=LOG_LEVELS)
    message = models.TextField()
    component = models.CharField(max_length=100, blank=True)
    branch = models.ForeignKey(Branch, on_delete=models.SET_NULL, null=True, blank=True)
    user = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'system_logs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['level'], name='idx_system_logs_level'),
            models.Index(fields=['created_at'], name='idx_system_logs_created_at'),
        ]

    def __str__(self):
        return f"Log {self.log_id} - {self.level}: {self.message[:50]}"


# ============================================================
# QUALITY INSPECTIONS & AUDITS
# ============================================================

class QualityInspection(models.Model):
    """Quality inspections of products/shipments."""
    INSPECTION_TYPES = [
        ('receiving', 'Receiving Inspection'),
        ('pre-shipment', 'Pre-Shipment Inspection'),
        ('random', 'Random Inspection'),
        ('customer', 'Customer Requested'),
    ]

    inspection_id = models.CharField(max_length=50, unique=True)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='quality_inspections')
    inspection_type = models.CharField(max_length=20, choices=INSPECTION_TYPES)
    related_entity_type = models.CharField(max_length=50, blank=True)
    related_entity_id = models.IntegerField(null=True, blank=True)
    inspected_by = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    inspection_date = models.DateTimeField(auto_now_add=True)
    passed = models.BooleanField()
    notes = models.TextField(blank=True)
    rework_required = models.BooleanField(default=False)

    class Meta:
        db_table = 'quality_inspections'
        ordering = ['-inspection_date']

    def __str__(self):
        return f"Inspection {self.inspection_id} - {self.get_inspection_type_display()}"


class InspectionLine(models.Model):
    """Lines of quality inspection."""
    inspection = models.ForeignKey(QualityInspection, on_delete=models.CASCADE, related_name='lines')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='inspection_lines')
    test_result = models.CharField(max_length=100, blank=True)
    passed = models.BooleanField(default=True)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'inspection_lines'
        unique_together = [['inspection', 'product']]

    def __str__(self):
        return f"{self.inspection.inspection_id} - {self.product.name}: {self.test_result}"


class Audit(models.Model):
    """System audits."""
    AUDIT_TYPES = [
        ('inventory', 'Inventory Audit'),
        ('compliance', 'Compliance Audit'),
        ('safety', 'Safety Audit'),
        ('financial', 'Financial Audit'),
    ]

    audit_id = models.CharField(max_length=50, unique=True)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='audits')
    audit_type = models.CharField(max_length=20, choices=AUDIT_TYPES)
    auditor = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    audit_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=[
            ('planned', 'Planned'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
        ],
        default='planned'
    )
    findings = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'audits'
        ordering = ['-audit_date']
        indexes = [
            models.Index(fields=['audit_date'], name='idx_audits_audit_date'),
            models.Index(fields=['status'], name='idx_audits_status'),
            models.Index(fields=['created_at'], name='idx_audits_created_at'),
        ]

    def __str__(self):
        return f"Audit {self.audit_id} - {self.get_audit_type_display()}"


# ============================================================
# NOTIFICATIONS & ANNOUNCEMENTS
# ============================================================

class Notification(models.Model):
    """System notifications."""
    NOTIFICATION_TYPES = [
        ('info', 'Information'),
        ('warning', 'Warning'),
        ('error', 'Error'),
        ('success', 'Success'),
    ]

    recipient = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES, default='info')
    is_read = models.BooleanField(default=False)
    related_entity_type = models.CharField(max_length=50, blank=True)
    related_entity_id = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_at'], name='idx_notifications_created_at'),
        ]

    def __str__(self):
        return f"Notification for {self.recipient} - {self.title}"


class Announcement(models.Model):
    """Company announcements."""
    title = models.CharField(max_length=200)
    content = models.TextField()
    target_audience = models.ManyToManyField(UserProfile, blank=True, related_name='announcements')
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    posted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'announcements'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_at'], name='idx_announcements_created_at'),
        ]

    def __str__(self):
        return self.title


# ============================================================
# SHIFTS & ATTENDANCE
# ============================================================

class AttendanceRecord(models.Model):
    """Employee attendance records."""
    ATTENDANCE_TYPES = [
        ('check_in', 'Check In'),
        ('check_out', 'Check Out'),
        ('break_start', 'Break Start'),
        ('break_end', 'Break End'),
    ]

    attendance_type = models.CharField(max_length=20, choices=ATTENDANCE_TYPES)
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='attendance_records')
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='attendance_records')
    timestamp = models.DateTimeField()
    location = models.CharField(max_length=100, blank=True)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        db_table = 'attendance_records'
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.employee} - {self.attendance_type} at {self.timestamp}"


class LeaveRequest(models.Model):
    """Employee leave requests."""
    LEAVE_TYPES = [
        ('vacation', 'Vacation'),
        ('sick', 'Sick Leave'),
        ('personal', 'Personal'),
        ('maternity', 'Maternity'),
        ('paternity', 'Paternity'),
        ('bereavement', 'Bereavement'),
    ]

    leave_id = models.CharField(max_length=50, unique=True)
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='leave_requests')
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPES)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
        ],
        default='pending'
    )
    approved_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'leave_requests'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status'], name='idx_leave_requests_status'),
            models.Index(fields=['created_at'], name='idx_leave_requests_created_at'),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(end_date__gte=F('start_date')), name='chk_leave_requests_end_gte_start'),
        ]

    def __str__(self):
        return f"Leave {self.leave_id} - {self.employee} ({self.get_leave_type_display()})"


# ============================================================
# TAGS & LABELS (for additional categorization)
# ============================================================

class Tag(models.Model):
    """Tags for additional product/entity categorization."""
    name = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200, blank=True)
    color = models.CharField(max_length=7, default='#6c757d')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'tags'
        ordering = ['name']
        indexes = [
            models.Index(fields=['created_at'], name='idx_tags_created_at'),
        ]

    def __str__(self):
        return self.name


class ProductTag(models.Model):
    """Product-tag associations."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='product_tags')
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE, related_name='products')

    class Meta:
        db_table = 'product_tags'
        constraints = [
            models.UniqueConstraint(fields=['product', 'tag'], name='uq_product_tag_product_tag'),
        ]

    def __str__(self):
        return f"{self.product.name} - {self.tag.name}"


# ============================================================
# SETTINGS & CONFIGURATION
# ============================================================

class SystemSetting(models.Model):
    """System-wide settings."""
    key = models.CharField(max_length=100, unique=True)
    value = models.TextField()
    description = models.CharField(max_length=200, blank=True)
    updated_by = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'system_settings'
        ordering = ['key']

    def __str__(self):
        return f"{self.key} = {self.value[:50]}"