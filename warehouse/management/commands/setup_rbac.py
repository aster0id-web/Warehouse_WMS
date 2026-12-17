from django.core.management.base import BaseCommand
from seed_db import setup_rbac


class Command(BaseCommand):
    help = "Create the 4 least-privilege WMS RBAC Groups and 4 demo user accounts."

    def handle(self, *args, **options):
        setup_rbac()
        self.stdout.write(self.style.SUCCESS("RBAC groups and demo users configured successfully."))
