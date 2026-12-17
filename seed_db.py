#!/usr/bin/env python
"""
Idempotent seed script for the Enterprise Warehouse & Logistics Management System (WMS).
Populates all 76 domain models with realistic operational data and configures 4 RBAC demo users/groups.
"""
import os
import random
from datetime import date, datetime, time, timedelta
from decimal import Decimal

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'warehouse_project.settings')
django.setup()

from django.apps import apps
from django.contrib.auth.models import Group, Permission as AuthPermission, User
from django.utils import timezone
from warehouse.models import (
    Role, Permission, UserProfile,
    Company, Branch, Department,
    Employee, Shift, EmployeeSchedule, AttendanceRecord, LeaveRequest,
    Customer, Supplier,
    VehicleType, Vehicle, Trailer, Route, RouteStop, Trip, DriverAssignment,
    FuelRecord, MaintenanceJob,
    ProductCategory, Brand, ProductVariant, Product, LotBatch,
    WarehouseZone, Aisle, Rack, Shelf, StorageLocation,
    InventoryCount, InventoryCountLine, StockMovement, StockMovementLine,
    Reservation, ReservationLine, InventoryAdjustment, AdjustmentLine,
    Replenishment, ReplenishmentLine,
    PurchaseOrder, PurchaseOrderLine, SalesOrder, SalesOrderLine,
    PickingTask, PickingTaskLine, PackingTask, PackingTaskLine,
    LoadingTask, LoadingTaskLine, DeliveryNote, DeliveryNoteLine,
    Shipment, ShipmentLine,
    ReturnRequest, ReturnLine, DamageReport, DamageLine,
    Warranty, CustomerComplaint,
    Invoice, InvoiceLine, Payment, TaxRate,
    TrackingEvent, QualityInspection, InspectionLine, Audit,
    Notification, Announcement,
    Tag, ProductTag, SystemSetting, SystemLog,
)

random.seed(42)


def _now():
    return timezone.now()


def setup_rbac():
    """Create 4 least-privilege Django Groups and 4 demo user accounts."""
    all_wh_perms = AuthPermission.objects.filter(content_type__app_label='warehouse')
    view_wh_perms = all_wh_perms.filter(codename__startswith='view_')
    clerk_models = {
        'product', 'lotbatch', 'storagelocation', 'inventorycount', 'inventorycountline',
        'stockmovement', 'stockmovementline', 'reservation', 'reservationline',
        'inventoryadjustment', 'adjustmentline', 'replenishment', 'replenishmentline',
        'pickingtask', 'pickingtaskline', 'packingtask', 'packingtaskline',
        'loadingtask', 'loadingtaskline', 'deliverynote', 'deliverynoteline',
    }
    clerk_perms = all_wh_perms.filter(content_type__model__in=clerk_models) | view_wh_perms
    manager_perms = all_wh_perms.exclude(codename__startswith='delete_')

    group_specs = {
        'WMS Admin': all_wh_perms,
        'Warehouse Manager': manager_perms,
        'Inventory Clerk': clerk_perms.distinct(),
        'Report Viewer': view_wh_perms,
    }
    groups = {}
    for gname, perms in group_specs.items():
        grp, _ = Group.objects.get_or_create(name=gname)
        grp.permissions.set(perms)
        groups[gname] = grp

    demo_users = [
        ('admin', 'admin123', 'admin@wms-ejust.edu.eg', True, True, 'WMS Admin'),
        ('manager', 'manager123', 'manager@wms-ejust.edu.eg', True, False, 'Warehouse Manager'),
        ('clerk', 'clerk123', 'clerk@wms-ejust.edu.eg', True, False, 'Inventory Clerk'),
        ('viewer', 'viewer123', 'viewer@wms-ejust.edu.eg', True, False, 'Report Viewer'),
    ]
    for username, pwd, email, is_staff, is_super, grp_name in demo_users:
        user, created = User.objects.get_or_create(username=username, defaults={'email': email})
        user.email = email
        user.is_staff = is_staff
        user.is_superuser = is_super
        user.set_password(pwd)
        user.save()
        user.groups.set([groups[grp_name]])
    print("  Configured 4 RBAC Groups and 4 demo users (admin, manager, clerk, viewer)")


def seed_core_auth_and_org():
    companies_data = [
        ('Acme Logistics', 'ACME01', 'Global logistics & 3PL warehousing'),
        ('Beta Supplies', 'BETA02', 'Industrial & MRO supplies'),
        ('Gamma Distribution', 'GAMMA03', 'Regional FMCG distribution'),
        ('Delta Warehousing', 'DELTA04', 'Cold-chain & bonded storage'),
        ('Epsilon Freight', 'EPSILON05', 'Intermodal freight carrier'),
    ]
    companies = []
    for name, code, desc in companies_data:
        c, _ = Company.objects.get_or_create(
            code=code,
            defaults={'name': name, 'description': desc, 'address': f'{name} HQ, Alexandria', 'phone': '03-555-0100', 'email': f'info@{code.lower()}.com'}
        )
        companies.append(c)

    branches = []
    for comp in companies[:3]:
        for j in range(1, 3):
            b, _ = Branch.objects.get_or_create(
                name=f'{comp.name} Branch {j}',
                company=comp,
                defaults={'code': f'{comp.code}B{j}', 'address': f'Logistics Park {j}, Borg El Arab', 'phone': f'03-555-01{j}0', 'email': f'branch{j}@{comp.code.lower()}.com'}
            )
            branches.append(b)

    departments = []
    for b in branches:
        for i, dname in enumerate(['Inbound Receiving', 'Inventory Control', 'Outbound Dispatch'], start=1):
            d, _ = Department.objects.get_or_create(
                name=dname,
                branch=b,
                defaults={'code': f'{b.code}-D{i}', 'description': f'{dname} department at {b.name}'}
            )
            departments.append(d)

    roles_data = [
        ('Warehouse Manager', 'Manages warehouse operations'),
        ('Driver', 'Operates vehicles and deliveries'),
        ('Inventory Clerk', 'Handles inventory management'),
        ('Purchasing Agent', 'Manages purchase orders'),
        ('Sales Representative', 'Handles sales orders'),
        ('Quality Inspector', 'Conducts quality inspections'),
        ('Logistics Coordinator', 'Coordinates shipments and routes'),
        ('Finance Officer', 'Handles invoices and payments'),
    ]
    roles = []
    for rname, rdesc in roles_data:
        r, _ = Role.objects.get_or_create(name=rname, defaults={'description': rdesc})
        roles.append(r)

    perm_data = [
        ('View Inventory', 'wms_view_inventory', 'Can view stock levels and locations', 'Inventory'),
        ('Adjust Stock', 'wms_adjust_stock', 'Can create inventory adjustments', 'Inventory'),
        ('Approve Purchase Order', 'wms_approve_po', 'Can approve inbound purchase orders', 'Procurement'),
        ('Dispatch Shipment', 'wms_dispatch_shipment', 'Can confirm outbound shipments', 'Logistics'),
        ('Manage Fleet', 'wms_manage_fleet', 'Can schedule vehicle maintenance', 'Fleet'),
        ('Issue Invoice', 'wms_issue_invoice', 'Can issue customer and vendor invoices', 'Finance'),
    ]
    perms_list = []
    for pname, codename, pdesc, ct in perm_data:
        perm, _ = Permission.objects.get_or_create(codename=codename, defaults={'name': pname, 'description': pdesc, 'content_type': ct})
        perms_list.append(perm)
    for idx, r in enumerate(roles):
        if idx == 0:
            r.permissions.set(perms_list)
        else:
            r.permissions.set([perms_list[idx % len(perms_list)], perms_list[0]])

    profiles = []
    for i in range(20):
        u, _ = User.objects.get_or_create(
            username=f'user{i:02d}',
            defaults={'email': f'user{i:02d}@wms-ejust.edu.eg', 'first_name': f'Staff', 'last_name': f'{i:02d}'}
        )
        prof, _ = UserProfile.objects.get_or_create(
            user=u,
            defaults={'employee_id': f'EMP{i:04d}', 'phone': f'010-5550-{i:04d}', 'email_verified': True}
        )
        prof.role.set([roles[i % len(roles)]])
        profiles.append(prof)

    # Also ensure demo users have UserProfiles
    for idx, uname in enumerate(['admin', 'manager', 'clerk', 'viewer'], start=100):
        u = User.objects.get(username=uname)
        prof, _ = UserProfile.objects.get_or_create(
            user=u,
            defaults={'employee_id': f'EMP{idx:04d}', 'phone': f'010-9900-{idx:04d}', 'email_verified': True}
        )
        prof.role.set([roles[0]])

    employees = []
    positions = ['Warehouse Supervisor', 'Forklift Operator', 'Inventory Specialist', 'Fleet Driver', 'QA Inspector']
    for i, prof in enumerate(profiles):
        emp, _ = Employee.objects.get_or_create(
            user_profile=prof,
            defaults={
                'branch': branches[i % len(branches)],
                'department': departments[i % len(departments)],
                'position': positions[i % len(positions)],
                'employment_type': random.choice(['full_time', 'part_time', 'contract']),
                'hire_date': date.today() - timedelta(days=random.randint(90, 900)),
                'is_active': True,
            }
        )
        employees.append(emp)

    shifts = []
    for sname, st, et in [
        ('Morning Shift', time(6, 0), time(14, 0)),
        ('Afternoon Shift', time(14, 0), time(22, 0)),
        ('Night Shift', time(22, 0), time(6, 0)),
    ]:
        s, _ = Shift.objects.get_or_create(name=sname, defaults={'start_time': st, 'end_time': et, 'description': f'{sname} operations'})
        shifts.append(s)

    if EmployeeSchedule.objects.count() == 0:
        for i, emp in enumerate(employees[:12]):
            EmployeeSchedule.objects.create(
                employee=emp,
                shift=shifts[i % len(shifts)],
                date=date.today() + timedelta(days=i % 5),
                is_working=True,
            )

    if AttendanceRecord.objects.count() == 0:
        for emp in employees[:12]:
            AttendanceRecord.objects.create(
                employee=emp,
                branch=emp.branch,
                attendance_type='clock_in',
                timestamp=_now() - timedelta(hours=4),
                location=emp.branch.name,
                notes='Shift start check-in',
            )

    for i, emp in enumerate(employees[:8]):
        LeaveRequest.objects.get_or_create(
            leave_id=f'LVE-{i+1:04d}',
            defaults={
                'employee': emp,
                'leave_type': random.choice(['vacation', 'sick', 'personal']),
                'start_date': date.today() + timedelta(days=5 + i),
                'end_date': date.today() + timedelta(days=8 + i),
                'reason': f'Scheduled leave request #{i+1}',
                'status': random.choice(['pending', 'approved', 'rejected']),
                'approved_by': profiles[0],
            }
        )
    print("  Seeded Core Auth, Organization, and HR (11 models)")
    return branches, profiles, employees


def seed_customers_and_suppliers():
    customers = []
    for i in range(1, 13):
        c, _ = Customer.objects.get_or_create(
            code=f'CUST{i:03d}',
            defaults={
                'name': f'Nile Retail Partner {i}',
                'description': f'Enterprise B2B customer #{i}',
                'address': f'{100 + i} El-Horreya Ave, Alexandria',
                'phone': f'03-480-{1000+i}',
                'email': f'orders@partner{i}.eg',
                'tax_id': f'TAX-EG-C{i:04d}',
                'credit_limit': Decimal(str(50000 + i * 5000)),
                'payment_terms': random.choice(['Net 30', 'Net 60', 'COD']),
            }
        )
        customers.append(c)

    suppliers = []
    for i in range(1, 11):
        s, _ = Supplier.objects.get_or_create(
            code=f'SUP{i:03d}',
            defaults={
                'name': f'Mediterranean Supply Co {i}',
                'description': f'Certified Tier-1 vendor #{i}',
                'address': f'Industrial Zone Block {i}, 10th of Ramadan',
                'phone': f'02-260-{2000+i}',
                'email': f'supply@vendor{i}.eg',
                'tax_id': f'TAX-EG-S{i:04d}',
                'contact_person': f'Eng. Karim {i}',
                'payment_terms': random.choice(['Net 30', 'Net 45']),
                'credit_limit': Decimal(str(100000 + i * 10000)),
            }
        )
        suppliers.append(s)
    print("  Seeded Customers & Suppliers (2 models)")
    return customers, suppliers


def seed_fleet(branches, employees):
    vt_specs = [
        ('Truck', 'Heavy-duty box truck', Decimal('12000.00')),
        ('Van', 'Last-mile delivery van', Decimal('2500.00')),
        ('Trailer', 'Semi-trailer tractor unit', Decimal('25000.00')),
        ('Container Ship', 'Maritime container vessel', Decimal('500000.00')),
        ('Cargo Plane', 'Air freight carrier', Decimal('90000.00')),
        ('Railcar', 'Intermodal railcar', Decimal('60000.00')),
    ]
    vtypes = []
    for name, desc, cap in vt_specs:
        vt, _ = VehicleType.objects.get_or_create(name=name, defaults={'description': desc, 'max_load_capacity': cap})
        vtypes.append(vt)

    vehicles = list(Vehicle.objects.all())
    for i in range(1, 16):
        plate = f'EG-WMS-{i:03d}'
        v, _ = Vehicle.objects.get_or_create(
            license_plate=plate,
            defaults={
                'vehicle_type': vtypes[i % 3],
                'brand': random.choice(['Mercedes-Benz', 'Volvo', 'Isuzu', 'MAN']),
                'model': random.choice(['Actros', 'FH16', 'NPR', 'TGX']),
                'year': 2020 + (i % 5),
                'color': random.choice(['White', 'Silver', 'Blue']),
                'vin': f'VIN1WMS2026000{i:04d}',
                'registration_number': f'REG-2026-{i:04d}',
                'purchased_date': date.today() - timedelta(days=365 + i * 20),
                'purchase_cost': Decimal(str(45000 + i * 2500)),
                'is_active': True,
            }
        )
        if v not in vehicles:
            vehicles.append(v)

    for i, v in enumerate(vehicles[:5], start=1):
        Trailer.objects.get_or_create(
            vehicle=v,
            defaults={
                'trailer_type': random.choice(['dry_van', 'refrigerated', 'flatbed']),
                'length_feet': random.choice([40, 48, 53]),
                'capacity_pallets': random.choice([24, 30, 32]),
                'serial_number': f'TRL-SN-{i:05d}',
            }
        )

    routes = []
    for i in range(min(5, len(branches))):
        orig = branches[i]
        dest = branches[(i + 1) % len(branches)]
        r, _ = Route.objects.get_or_create(
            name=f'Corridor {orig.code} -> {dest.code}',
            defaults={
                'description': f'Primary logistics corridor from {orig.name} to {dest.name}',
                'origin_branch': orig,
                'destination_branch': dest,
                'distance_km': Decimal(str(45 + i * 35)),
                'estimated_duration_min': 60 + i * 30,
            }
        )
        routes.append(r)

    if RouteStop.objects.count() == 0:
        for r in routes:
            for seq in (1, 2):
                RouteStop.objects.create(
                    route=r,
                    stop_name=f'{r.name} Hub {seq}',
                    address=f'Highway Km {seq * 25}',
                    sequence=seq,
                    is_required=True,
                )

    trips = list(Trip.objects.all())
    if not trips:
        for i in range(10):
            t = Trip.objects.create(
                vehicle=vehicles[i % len(vehicles)],
                route=routes[i % len(routes)],
                driver=employees[i % len(employees)],
                departure_time=_now() - timedelta(days=10 - i, hours=2),
                arrival_time=_now() - timedelta(days=10 - i),
                status=random.choice(['scheduled', 'in_progress', 'completed']),
                actual_distance_km=Decimal(str(50 + i * 15)),
                fuel_used_liters=Decimal(str(18 + i * 3)),
                fuel_cost=Decimal(str(350 + i * 50)),
                notes=f'Scheduled dispatch trip #{i+1}',
            )
            trips.append(t)

    if DriverAssignment.objects.count() == 0:
        for t in trips:
            DriverAssignment.objects.create(employee=t.driver, trip=t, status='assigned')

    if FuelRecord.objects.count() == 0:
        for i, t in enumerate(trips):
            FuelRecord.objects.create(
                trip=t,
                liters=Decimal(str(25 + i * 2)),
                cost=Decimal(str(450 + i * 35)),
                price_per_liter=Decimal('18.00'),
                station_name=f'TotalEnergies Station {i % 3 + 1}',
                location='Cairo-Alexandria Desert Rd',
            )

    if MaintenanceJob.objects.count() == 0:
        for i, v in enumerate(vehicles[:8]):
            MaintenanceJob.objects.create(
                vehicle=v,
                description=f'Preventive inspection & oil service #{i+1}',
                job_type=random.choice(['routine', 'repair', 'inspection']),
                scheduled_date=date.today() + timedelta(days=i - 3),
                cost=Decimal(str(1200 + i * 250)),
                mileage_at_service=45000 + i * 3200,
                mechanic='Eng. Tarek Hassan',
                is_completed=(i % 2 == 0),
            )
    print("  Seeded Fleet & Logistics (9 models)")
    return routes, trips


def seed_products_and_storage(branches):
    cats = []
    for i, cname in enumerate(['Electronics', 'Industrial Motors', 'Cold Chain', 'Packaging', 'Safety Gear'], start=1):
        c, _ = ProductCategory.objects.get_or_create(
            code=f'CAT{i:02d}',
            defaults={'name': cname, 'description': f'{cname} inventory category'}
        )
        cats.append(c)

    brands = []
    for i, (bname, orig) in enumerate([
        ('Siemens', 'Germany'), ('Schneider', 'France'), ('Bosch', 'Germany'),
        ('Honeywell', 'USA'), ('ABB', 'Switzerland')
    ], start=1):
        b, _ = Brand.objects.get_or_create(
            code=f'BRD{i:02d}',
            defaults={'name': bname, 'country_of_origin': orig}
        )
        brands.append(b)

    variants = []
    for i, (vname, suf) in enumerate([('Standard Unit', '-STD'), ('Heavy Duty', '-HD'), ('Export Pack', '-EXP')], start=1):
        v, _ = ProductVariant.objects.get_or_create(
            sku_suffix=suf,
            defaults={'name': vname, 'attributes': {'grade': vname, 'tier': i}}
        )
        variants.append(v)

    products = []
    prod_specs = [
        ('SKU-1001', 'Industrial Servo Motor 5kW', 0, 12.5, 15, 200),
        ('SKU-1002', 'PLC Control Module X20', 0, 1.2, 20, 150),
        ('SKU-1003', 'Hydraulic Pump Assembly', 1, 18.0, 10, 100),
        ('SKU-1004', 'Thermal Pallet Sensor', 2, 0.4, 30, 500),
        ('SKU-1005', 'Insulated Cold-Chain Crate', 2, 4.5, 25, 300),
        ('SKU-1006', 'Heavy Corrugated Carton 60x40', 3, 0.8, 100, 2000),
        ('SKU-1007', 'Stretch Wrap Roll 500mm', 3, 2.2, 50, 800),
        ('SKU-1008', 'ANSI Safety Helmet', 4, 0.5, 40, 400),
        ('SKU-1009', 'Steel-Toe Safety Boots', 4, 1.4, 25, 250),
        ('SKU-1010', 'Variable Frequency Drive 15HP', 1, 9.8, 12, 120),
    ]
    for i, (sku, name, cidx, wt, rop, maxs) in enumerate(prod_specs):
        p, _ = Product.objects.get_or_create(
            sku=sku,
            defaults={
                'name': name,
                'description': f'Enterprise specification {name}',
                'brand': brands[i % len(brands)],
                'category': cats[cidx],
                'unit_of_measure': 'pcs',
                'weight_per_unit': Decimal(str(wt)),
                'length_cm': Decimal('40.00'),
                'width_cm': Decimal('30.00'),
                'height_cm': Decimal('25.00'),
                'reorder_point': rop,
                'max_stock_level': maxs,
            }
        )
        if p.length_cm is None:
            p.length_cm = Decimal('40.00')
            p.width_cm = Decimal('30.00')
            p.height_cm = Decimal('25.00')
            p.save()
        products.append(p)

    for idx, v in enumerate(variants):
        if v.product is None and products:
            v.product = products[idx % len(products)]
            v.save()

    if LotBatch.objects.count() == 0:
        for i, p in enumerate(products):
            LotBatch.objects.create(
                product=p,
                lot_number=f'LOT-2026-{i+1:03d}',
                batch_number=f'BCH-{i+1:03d}',
                production_date=date.today() - timedelta(days=30 + i * 5),
                expiration_date=date.today() + timedelta(days=365 + i * 30),
                quantity=random.randint(20, 180),
                country_of_origin='Egypt',
                received_date=date.today() - timedelta(days=10),
            )

    tags = []
    for tname, col in [('Fragile', '#dc3545'), ('Fast-Moving', '#0d6efd'), ('Cold-Chain', '#0dcaf0'), ('Hazmat-Free', '#198754')]:
        t, _ = Tag.objects.get_or_create(name=tname, defaults={'description': f'{tname} items', 'color': col})
        tags.append(t)

    if ProductTag.objects.count() == 0:
        for i, p in enumerate(products):
            ProductTag.objects.create(product=p, tag=tags[i % len(tags)])

    zones, aisles, racks, shelves, locations = [], [], [], [], []
    for bi, b in enumerate(branches[:3], start=1):
        for zi, zname in enumerate(['Receiving Zone', 'Bulk Storage Zone', 'Cold Storage Zone'], start=1):
            z, _ = WarehouseZone.objects.get_or_create(
                branch=b,
                code=f'Z{bi}{zi}',
                defaults={'name': zname, 'description': f'{zname} in {b.name}', 'area_sqm': Decimal(str(400 + zi * 150))}
            )
            zones.append(z)
            a, _ = Aisle.objects.get_or_create(zone=z, code=f'A{zi}', defaults={'length_m': Decimal('25.00')})
            aisles.append(a)
            rk, _ = Rack.objects.get_or_create(aisle=a, level=1, position='L', defaults={'capacity_pallets': 20})
            racks.append(rk)
            sh, _ = Shelf.objects.get_or_create(rack=rk, level=1, position='01', defaults={'capacity_units': 200})
            shelves.append(sh)
            loc_code = f'{b.code}-{z.code}-{a.code}-R1-S1'
            loc, _ = StorageLocation.objects.get_or_create(
                code=loc_code,
                defaults={'zone': z, 'aisle': a, 'rack': rk, 'shelf': sh}
            )
            locations.append(loc)

    print("  Seeded Products, Tags & Storage Hierarchy (12 models)")
    return products, zones, locations


def seed_inventory_ops(branches, profiles, products, zones, locations):
    if InventoryCount.objects.count() == 0:
        for i in range(4):
            ic = InventoryCount.objects.create(
                name=f'Cycle Count Q4 #{i+1}',
                branch=branches[i % len(branches)],
                zone=zones[i % len(zones)],
                count_date=date.today() - timedelta(days=i * 7),
                status='completed',
                notes='Quarterly physical cycle count',
            )
            for loc in locations[:3]:
                exp_q = random.randint(40, 120)
                act_q = exp_q + random.randint(-3, 3)
                InventoryCountLine.objects.create(
                    count=ic,
                    storage_location=loc,
                    expected_quantity=exp_q,
                    actual_quantity=act_q,
                    variance=act_q - exp_q,
                    variance_percentage=Decimal(str(round(((act_q - exp_q) / exp_q) * 100, 2))),
                    checked_by=profiles[0],
                )

    if StockMovement.objects.count() == 0:
        for i in range(1, 9):
            sm = StockMovement.objects.create(
                reference_number=f'MOV-2026-{i:04d}',
                movement_type=random.choice(['inbound', 'outbound', 'transfer']),
                status='completed',
                branch=branches[i % len(branches)],
                created_by=profiles[0],
            )
            for j in range(2):
                p = products[(i + j) % len(products)]
                qty = random.randint(10, 80)
                uc = Decimal(str(round(random.uniform(25, 250), 2)))
                StockMovementLine.objects.create(
                    movement=sm,
                    product=p,
                    storage_location=locations[(i + j) % len(locations)],
                    quantity=qty,
                    previous_quantity=20,
                    new_quantity=20 + qty,
                    unit_cost=uc,
                    total_value=uc * qty,
                )

    if Reservation.objects.count() == 0:
        for i in range(1, 5):
            res = Reservation.objects.create(
                reservation_id=f'RES-2026-{i:04d}',
                created_by=profiles[0],
                confirmed_at=_now(),
            )
            ReservationLine.objects.create(
                reservation=res,
                product=products[i % len(products)],
                storage_location=locations[i % len(locations)],
                quantity_reserved=15 + i * 2,
                quantity_allocated=10 + i,
            )

    if InventoryAdjustment.objects.count() == 0:
        for i in range(1, 4):
            adj = InventoryAdjustment.objects.create(
                adjustment_id=f'ADJ-2026-{i:04d}',
                branch=branches[i % len(branches)],
                adjustment_type=random.choice(['increase', 'decrease']),
                reason='Cycle count variance reconciliation',
                status='approved',
                adjusted_by=profiles[0],
            )
            AdjustmentLine.objects.create(
                adjustment=adj,
                product=products[i % len(products)],
                storage_location=locations[i % len(locations)],
                old_quantity=50,
                new_quantity=55,
                reason_detail='Found unopened carton in overflow rack',
                unit_cost=Decimal('45.00'),
            )

    if Replenishment.objects.count() == 0:
        for i in range(1, 4):
            rep = Replenishment.objects.create(
                replenishment_id=f'REP-2026-{i:04d}',
                branch=branches[i % len(branches)],
                replenishment_type='auto',
                status='completed',
                created_by=profiles[0],
            )
            ReplenishmentLine.objects.create(
                replenishment=rep,
                product=products[i % len(products)],
                storage_location=locations[i % len(locations)],
                quantity=30 + i * 10,
            )
    print("  Seeded Inventory Operations (10 models)")


def seed_orders_fulfillment_finance(branches, profiles, customers, suppliers, products, locations, routes):
    pos = list(PurchaseOrder.objects.all())
    if not pos:
        for i in range(1, 9):
            po = PurchaseOrder.objects.create(
                po_number=f'PO-2026-{i:04d}',
                supplier=suppliers[i % len(suppliers)],
                branch=branches[i % len(branches)],
                status=random.choice(['submitted', 'approved', 'partially_received', 'received']),
                order_date=date.today() - timedelta(days=20 - i),
                expected_delivery=date.today() + timedelta(days=i),
                total_amount=Decimal('0.00'),
                tax_amount=Decimal('0.00'),
                created_by=profiles[0],
            )
            total = Decimal('0.00')
            for j in range(2):
                p = products[(i + j) % len(products)]
                qty = random.randint(20, 60)
                rec = qty if po.status == 'received' else random.randint(0, qty)
                up = Decimal(str(round(random.uniform(30, 300), 2)))
                lp = up * qty
                total += lp
                PurchaseOrderLine.objects.create(
                    purchase_order=po,
                    product=p,
                    quantity_ordered=qty,
                    quantity_received=rec,
                    unit_price=up,
                    total_price=lp,
                    expected_date=po.expected_delivery,
                )
            po.tax_amount = (total * Decimal('0.14')).quantize(Decimal('0.01'))
            po.total_amount = total + po.tax_amount
            po.save()
            pos.append(po)

    sos = list(SalesOrder.objects.all())
    if not sos:
        statuses = ['confirmed', 'processing', 'shipped', 'delivered', 'shipped', 'delivered', 'confirmed', 'delivered']
        for i in range(1, 9):
            so = SalesOrder.objects.create(
                order_number=f'SO-2026-{i:04d}',
                customer=customers[i % len(customers)],
                branch=branches[i % len(branches)],
                status=statuses[i - 1],
                order_date=date.today() - timedelta(days=15 - i),
                expected_delivery=date.today() + timedelta(days=3 + i),
                subtotal=Decimal('0.00'),
                tax_amount=Decimal('0.00'),
                total_amount=Decimal('0.00'),
                discount_percent=Decimal('5.00'),
                payment_term='Net 30',
                created_by=profiles[0],
            )
            sub = Decimal('0.00')
            for j in range(2):
                p = products[(i + j) % len(products)]
                qty = random.randint(5, 25)
                up = Decimal(str(round(random.uniform(50, 450), 2)))
                lp = up * qty
                sub += lp
                SalesOrderLine.objects.create(
                    sales_order=so,
                    product=p,
                    quantity=qty,
                    unit_price=up,
                    total_price=lp,
                    warehouse_location=locations[j % len(locations)],
                )
            so.subtotal = sub
            so.tax_amount = (sub * Decimal('0.14')).quantize(Decimal('0.01'))
            so.total_amount = sub + so.tax_amount
            so.save()
            sos.append(so)

    shipments = list(Shipment.objects.all())
    if not shipments:
        for i, so in enumerate(sos[:6], start=1):
            sh = Shipment.objects.create(
                shipment_id=f'SHP-2026-{i:04d}',
                customer=so.customer,
                branch=so.branch,
                shipment_type='outbound',
                status=random.choice(['in_transit', 'delivered', 'ready_for_pickup', 'exception']),
                route=routes[i % len(routes)],
                total_weight=Decimal(str(120 + i * 25)),
                total_volume=Decimal(str(4.5 + i)),
                created_by=profiles[0],
            )
            for line in so.lines.all():
                ShipmentLine.objects.create(
                    shipment=sh,
                    product=line.product,
                    quantity=line.quantity,
                    warehouse_location=line.warehouse_location,
                )
            shipments.append(sh)

    if PickingTask.objects.count() == 0:
        for i, so in enumerate(sos[:5], start=1):
            pt = PickingTask.objects.create(
                task_id=f'PICK-2026-{i:04d}',
                sales_order=so,
                branch=so.branch,
                status='completed',
                priority='high' if i % 2 == 0 else 'normal',
                created_by=profiles[0],
            )
            for line in so.lines.all():
                PickingTaskLine.objects.create(
                    picking_task=pt,
                    product=line.product,
                    quantity_to_pick=line.quantity,
                    quantity_picked=line.quantity,
                    storage_location=line.warehouse_location,
                )

    if PackingTask.objects.count() == 0:
        for i, sh in enumerate(shipments[:5], start=1):
            pk = PackingTask.objects.create(
                task_id=f'PACK-2026-{i:04d}',
                shipment=sh,
                branch=sh.branch,
                status='completed',
                created_by=profiles[0],
            )
            for line in sh.lines.all():
                PackingTaskLine.objects.create(
                    packing_task=pk,
                    product=line.product,
                    quantity_to_pack=line.quantity,
                    quantity_packed=line.quantity,
                    storage_location=line.warehouse_location,
                )

    if LoadingTask.objects.count() == 0:
        for i, sh in enumerate(shipments[:5], start=1):
            lt = LoadingTask.objects.create(
                task_id=f'LOAD-2026-{i:04d}',
                shipment=sh,
                branch=sh.branch,
                status='completed',
                created_by=profiles[0],
            )
            for line in sh.lines.all():
                LoadingTaskLine.objects.create(
                    loading_task=lt,
                    product=line.product,
                    quantity_to_load=line.quantity,
                    quantity_loaded=line.quantity,
                    storage_location=line.warehouse_location,
                )

    if DeliveryNote.objects.count() == 0:
        for i, so in enumerate(sos[:5], start=1):
            dn = DeliveryNote.objects.create(
                delivery_note_id=f'DN-2026-{i:04d}',
                sales_order=so,
                branch=so.branch,
                delivered_by=profiles[0],
                delivery_date=_now() - timedelta(days=i),
                status='delivered',
            )
            for line in so.lines.all():
                DeliveryNoteLine.objects.create(
                    delivery_note=dn,
                    product=line.product,
                    quantity_ordered=line.quantity,
                    quantity_delivered=line.quantity,
                )

    if TaxRate.objects.count() == 0:
        for tname, rate in [('Egypt VAT Standard', '14.00'), ('Industrial Duty', '5.00'), ('Zero-Rated Export', '0.00')]:
            TaxRate.objects.create(name=tname, rate=Decimal(rate), description=f'{tname} tax rate')

    default_tax = TaxRate.objects.first()

    if Invoice.objects.count() == 0:
        for i, so in enumerate(sos[:6], start=1):
            inv = Invoice.objects.create(
                invoice_id=f'INV-2026-{i:04d}',
                sales_order=so,
                invoice_type='sales',
                issue_date=so.order_date,
                due_date=so.order_date + timedelta(days=30),
                total_amount=so.total_amount,
                tax_amount=so.tax_amount,
                tax_rate=default_tax,
                status='paid' if i <= 4 else 'sent',
                branch=so.branch,
                created_by=profiles[0],
            )
            for line in so.lines.all():
                InvoiceLine.objects.create(
                    invoice=inv,
                    description=line.product.name,
                    quantity=line.quantity,
                    unit_price=line.unit_price,
                    total_price=line.total_price,
                )
            if inv.status == 'paid':
                Payment.objects.create(
                    payment_id=f'PAY-2026-{i:04d}',
                    invoice=inv,
                    amount=inv.total_amount,
                    payment_method='bank_transfer',
                    transaction_id=f'TXN-EG-{10000+i}',
                    payment_date=timezone.make_aware(datetime.combine(inv.issue_date + timedelta(days=5), time.min)),
                    branch=inv.branch,
                    recorded_by=profiles[0],
                )
    if default_tax:
        Invoice.objects.filter(tax_rate__isnull=True).update(tax_rate=default_tax)

    print("  Seeded Orders, Fulfillment, Shipments & Finance (18 models)")
    return sos


def seed_returns_qa_logs(branches, profiles, customers, products, locations, sos):
    if ReturnRequest.objects.count() == 0:
        for i in range(1, 5):
            rr = ReturnRequest.objects.create(
                return_id=f'RET-2026-{i:04d}',
                customer=customers[i % len(customers)],
                sales_order=sos[i % len(sos)],
                branch=branches[i % len(branches)],
                status=random.choice(['pending', 'approved', 'completed']),
                return_reason='Damaged outer packaging during transit',
                return_date=date.today() - timedelta(days=i),
                processed_by=profiles[0],
            )
            ReturnLine.objects.create(
                return_request=rr,
                product=products[i % len(products)],
                quantity_returned=2,
                quantity_accepted=2,
                quantity_rejected=0,
                reason='Box crushed',
                storage_location=locations[0],
            )

    if DamageReport.objects.count() == 0:
        for i in range(1, 4):
            dr = DamageReport.objects.create(
                damage_id=f'DMG-2026-{i:04d}',
                branch=branches[i % len(branches)],
                reported_by=profiles[0],
                status=random.choice(['reported', 'investigating', 'closed']),
                cause='Forklift handling impact',
            )
            DamageLine.objects.create(
                damage_report=dr,
                product=products[i % len(products)],
                quantity_damaged=1,
                storage_location=locations[i % len(locations)],
                cause_detail='Pallet corner impact',
            )

    if Warranty.objects.count() == 0:
        for i in range(1, 6):
            Warranty.objects.create(
                warranty_id=f'WAR-2026-{i:04d}',
                product=products[i % len(products)],
                customer=customers[i % len(customers)],
                branch=branches[i % len(branches)],
                purchase_date=date.today() - timedelta(days=60),
                warranty_start=date.today() - timedelta(days=60),
                warranty_end=date.today() + timedelta(days=305),
                terms='12-month standard manufacturer warranty',
            )

    if CustomerComplaint.objects.count() == 0:
        for i in range(1, 5):
            CustomerComplaint.objects.create(
                complaint_id=f'CMP-2026-{i:04d}',
                customer=customers[i % len(customers)],
                branch=branches[i % len(branches)],
                product=products[i % len(products)],
                complaint_type=random.choice(['delivery', 'quality', 'damage']),
                status=random.choice(['new', 'under_review', 'resolved']),
                description=f'Customer inquiry regarding delivery SLA #{i}',
            )

    if TrackingEvent.objects.count() == 0:
        for i in range(1, 11):
            TrackingEvent.objects.create(
                tracking_number=f'TRK-2026-{i:05d}',
                event_type=random.choice(['scan', 'departure', 'arrival', 'delivery']),
                description=f'Shipment checkpoint scan #{i}',
                location='Borg El Arab Logistics Hub',
                occurred_at=_now() - timedelta(hours=i * 3),
                branch=branches[i % len(branches)],
            )

    if QualityInspection.objects.count() == 0:
        for i in range(1, 6):
            qi = QualityInspection.objects.create(
                inspection_id=f'QA-2026-{i:04d}',
                branch=branches[i % len(branches)],
                inspection_type=random.choice(['receiving', 'pre-shipment']),
                inspected_by=profiles[0],
                passed=(i % 4 != 0),
                notes=f'QA check batch #{i}',
                rework_required=(i % 4 == 0),
            )
            InspectionLine.objects.create(
                inspection=qi,
                product=products[i % len(products)],
                test_result='Passed visual & dimensional tolerance',
                passed=qi.passed,
            )

    if Audit.objects.count() == 0:
        for i in range(1, 4):
            Audit.objects.create(
                audit_id=f'AUD-2026-{i:04d}',
                branch=branches[i % len(branches)],
                audit_type=random.choice(['inventory', 'safety', 'compliance']),
                auditor=profiles[0],
                audit_date=date.today() - timedelta(days=i * 10),
                status='completed',
                findings='All safety aisles clear; inventory variance < 0.5%',
            )

    if Notification.objects.count() == 0:
        for i in range(1, 8):
            Notification.objects.create(
                recipient=profiles[i % len(profiles)],
                title=f'WMS Alert #{i}',
                message=f'Operational update for warehouse shift #{i}',
                notification_type=random.choice(['info', 'warning', 'success']),
                is_read=(i % 2 == 0),
            )

    if Announcement.objects.count() == 0:
        for i in range(1, 4):
            Announcement.objects.create(
                title=f'Q4 Peak Season Operations Notice #{i}',
                content='All dock doors operating on extended dispatch schedule.',
                created_by=profiles[0],
            )

    for k, v, d in [
        ('wms.company_name', 'E-JUST Enterprise WMS', 'Primary system display name'),
        ('wms.default_currency', 'EGP', 'Default financial currency'),
        ('wms.low_stock_threshold_pct', '20', 'Alert threshold percentage'),
    ]:
        SystemSetting.objects.get_or_create(key=k, defaults={'value': v, 'description': d, 'updated_by': profiles[0]})

    if SystemLog.objects.count() == 0:
        for i in range(1, 8):
            SystemLog.objects.create(
                log_id=f'LOG-2026-{i:05d}',
                level=random.choice(['info', 'info', 'warning', 'error']),
                message=f'WMS Control Tower operational event #{i}',
                component=random.choice(['InventoryEngine', 'OrderRouter', 'FleetTracker']),
                branch=branches[i % len(branches)],
                user=profiles[0],
            )
    print("  Seeded Returns, QA, Tracking, Notifications & Logs (14 models)")


def main():
    print("Seeding Enterprise WMS database (all 76 models + RBAC)...")
    setup_rbac()
    branches, profiles, employees = seed_core_auth_and_org()
    customers, suppliers = seed_customers_and_suppliers()
    routes, trips = seed_fleet(branches, employees)
    products, zones, locations = seed_products_and_storage(branches)
    seed_inventory_ops(branches, profiles, products, zones, locations)
    sos = seed_orders_fulfillment_finance(branches, profiles, customers, suppliers, products, locations, routes)
    seed_returns_qa_logs(branches, profiles, customers, products, locations, sos)

    models = list(apps.get_app_config('warehouse').get_models())
    empty = [m.__name__ for m in models if m.objects.count() == 0]
    total_rows = sum(m.objects.count() for m in models)
    print(f"\nVerification: {len(models) - len(empty)}/{len(models)} models populated, {total_rows} total rows.")
    if empty:
        print("Empty models:", empty)


if __name__ == '__main__':
    main()
