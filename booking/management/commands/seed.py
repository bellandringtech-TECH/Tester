from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from booking.models import Train


class Command(BaseCommand):
    help = "Seed demo users and trains"

    def handle(self, *args, **opts):
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@rail.com", "admin123")
        if not User.objects.filter(username="tester").exists():
            User.objects.create_user("tester", "tester@rail.com", "test123")
        data = [
            ("12601", "Chennai Mail", "Chennai", "Kochi", "20:00", "08:30", 100, 750),
            ("12623", "Trivandrum Mail", "Chennai", "Trivandrum", "19:45", "07:15", 80, 820),
            ("16345", "Netravati Exp", "Mumbai", "Kochi", "11:15", "09:00", 60, 1150),
            ("12076", "Jan Shatabdi", "Kozhikode", "Trivandrum", "05:30", "12:55", 120, 420),
            ("22633", "Nizamuddin Exp", "Delhi", "Trivandrum", "10:00", "04:40", 50, 1800),
        ]
        for n, name, s, d, dep, arr, seats, fare in data:
            Train.objects.get_or_create(number=n, defaults=dict(
                name=name, source=s, destination=d, departure_time=dep,
                arrival_time=arr, total_seats=seats, available_seats=seats, fare=fare))
        self.stdout.write(self.style.SUCCESS("Seeded. admin/admin123, tester/test123"))
