import random
from datetime import timedelta

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from django.utils import timezone

from alerts.models import Alert
from devices.models import Device, Room
from sensors.models import SensorData


class Command(BaseCommand):
    help = "Seed realistic demo data for EcoSmart."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=7, help="How many days of sensor history to generate")
        parser.add_argument("--devices", type=int, default=8, help="Number of devices to create")
        parser.add_argument("--samples-per-device", type=int, default=240, help="Telemetry points per device")

    def handle(self, *args, **opts):
        days = max(1, min(int(opts["days"]), 30))
        device_count = max(2, min(int(opts["devices"]), 50))
        samples = max(50, min(int(opts["samples_per_device"]), 2000))

        admin_group, _ = Group.objects.get_or_create(name="Admin")
        user_group, _ = Group.objects.get_or_create(name="User")

        admin, _ = User.objects.get_or_create(username="admin")
        if not admin.has_usable_password():
            admin.set_password("admin12345")
        admin.is_staff = True
        admin.save()
        admin.groups.add(admin_group)

        user, _ = User.objects.get_or_create(username="demo")
        if not user.has_usable_password():
            user.set_password("demo12345")
            user.save()
        user.groups.add(user_group)

        rooms = []
        for floor in [0, 1, 2]:
            for name in ["Lobby", "Lab", "Office", "Server Room"]:
                r, _ = Room.objects.get_or_create(name=f"{name} {floor}", floor=floor)
                rooms.append(r)

        types = [Device.DeviceType.HVAC, Device.DeviceType.LIGHTING, Device.DeviceType.METER, Device.DeviceType.AIR, Device.DeviceType.WATER]
        devices = []
        for i in range(device_count):
            d, _ = Device.objects.get_or_create(
                name=f"Device {i+1}",
                defaults={
                    "device_type": random.choice(types),
                    "room": random.choice(rooms),
                    "status": random.choice([Device.Status.ONLINE, Device.Status.ON, Device.Status.ECO]),
                    "location": "Building A",
                    "power_consumption_watts": round(random.uniform(20, 850), 2),
                    "last_active": timezone.now(),
                },
            )
            d.assigned_users.add(user)
            devices.append(d)

        # Alerts (threshold configs)
        Alert.objects.get_or_create(alert_type=Alert.AlertType.ENERGY, defaults={"threshold": 4.0, "severity": Alert.Severity.HIGH, "is_active": True})
        Alert.objects.get_or_create(alert_type=Alert.AlertType.AIR_QUALITY, defaults={"threshold": 140, "severity": Alert.Severity.MEDIUM, "is_active": True})
        Alert.objects.get_or_create(alert_type=Alert.AlertType.TEMPERATURE, defaults={"threshold": 30.0, "severity": Alert.Severity.MEDIUM, "is_active": True})

        start = timezone.now() - timedelta(days=days)

        # Create sensor history (bulk)
        batch = []
        for d in devices:
            base_temp = random.uniform(21, 26)
            base_h = random.uniform(40, 65)
            for j in range(samples):
                ts = start + (timedelta(seconds=(days * 86400) * (j / samples)))
                temp = base_temp + random.uniform(-2.5, 2.5)
                humidity = base_h + random.uniform(-8, 8)
                energy = max(0.1, random.uniform(0.4, 6.5))
                water = max(0.0, random.uniform(0.0, 3.5))
                aqi = int(max(10, min(200, random.gauss(80, 25))))
                batch.append(
                    SensorData(
                        device=d,
                        temperature_c=round(temp, 2),
                        humidity_pct=round(humidity, 2),
                        air_quality_index=aqi,
                        water_usage_lpm=round(water, 2),
                        energy_kw=round(energy, 3),
                        timestamp=ts,
                    )
                )

        SensorData.objects.bulk_create(batch, batch_size=5000)

        self.stdout.write(self.style.SUCCESS("Seeded demo data."))
        self.stdout.write("Login:")
        self.stdout.write("  admin / admin12345 (Admin)")
        self.stdout.write("  demo  / demo12345  (User)")

