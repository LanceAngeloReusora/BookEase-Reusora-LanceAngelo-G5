"""Create the demo OWNER and ADMIN accounts and sample bookkeeping data.

Safe to run on every deploy: existing accounts and records are left untouched.
Test-only passwords can be overridden with DEMO_OWNER_PASSWORD / DEMO_ADMIN_PASSWORD.
"""
import os
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from bookkeeping.models import Category, Customer, Supplier, Transaction

OWNER_EMAIL = "owner.demo@bookease.test"
ADMIN_EMAIL = "admin.demo@bookease.test"


class Command(BaseCommand):
    help = "Create demo OWNER/ADMIN accounts and sample data (idempotent)."

    @transaction.atomic
    def handle(self, *args, **options):
        owner_password = os.environ.get("DEMO_OWNER_PASSWORD", "Owner-Demo-2026")
        admin_password = os.environ.get("DEMO_ADMIN_PASSWORD", "Admin-Demo-2026")

        admin, made = User.objects.get_or_create(
            email=ADMIN_EMAIL,
            defaults={"full_name": "Demo Administrator", "role": User.Role.ADMIN, "is_superuser": True},
        )
        if made:
            admin.set_password(admin_password)
            admin.save()

        owner, made = User.objects.get_or_create(
            email=OWNER_EMAIL,
            defaults={"full_name": "Demo Owner", "business_name": "Demo Sari-Sari Store", "role": User.Role.OWNER},
        )
        if made:
            owner.set_password(owner_password)
            owner.save()

        if Transaction.objects.filter(user=owner).exists():
            self.stdout.write("Demo data already present; nothing to add.")
            return

        sales = Category.objects.create(user=owner, name="Sales", type="INCOME")
        services = Category.objects.create(user=owner, name="Services", type="INCOME")
        rent = Category.objects.create(user=owner, name="Rent", type="EXPENSE")
        supplies = Category.objects.create(user=owner, name="Supplies", type="EXPENSE")
        utilities = Category.objects.create(user=owner, name="Utilities", type="EXPENSE")
        cruz = Customer.objects.create(user=owner, name="Maria Cruz", email="maria@example.com", phone="0917 123 4567")
        santos = Customer.objects.create(user=owner, name="Santos Catering", phone="0918 765 4321")
        metro = Supplier.objects.create(user=owner, name="Metro Wholesale", phone="0920 111 2222")
        power = Supplier.objects.create(user=owner, name="City Power Co.")

        today = timezone.localdate()
        rows = [
            (2, "INCOME", sales, "1850.00", "Daily sales", cruz, None),
            (3, "INCOME", services, "2400.00", "Catering order", santos, None),
            (5, "EXPENSE", supplies, "980.50", "Restock goods", None, metro),
            (7, "INCOME", sales, "1320.00", "Weekend sales", None, None),
            (9, "EXPENSE", utilities, "1450.75", "Electric bill", None, power),
            (12, "EXPENSE", rent, "6500.00", "Monthly stall rent", None, None),
            (14, "INCOME", sales, "2105.25", "Daily sales", cruz, None),
            (18, "EXPENSE", supplies, "760.00", "Packaging", None, metro),
        ]
        for days_ago, kind, category, amount, note, customer, supplier in rows:
            Transaction.objects.create(
                user=owner, type=kind, category=category, amount=Decimal(amount),
                transaction_date=today - timedelta(days=days_ago), description=note,
                customer=customer, supplier=supplier,
            )
        self.stdout.write(self.style.SUCCESS("Demo accounts and sample data created."))
