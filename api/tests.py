import os
from datetime import datetime, timezone

from django.contrib.auth.models import Group, User
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from alerts.models import Alert, AlertEvent
from devices.models import Device, Room
from sensors.models import SensorData


class ApiRbacTests(TestCase):
    def setUp(self):
        self.admin_group, _ = Group.objects.get_or_create(name="Admin")
        self.user_group, _ = Group.objects.get_or_create(name="User")

        self.admin = User.objects.create_user(username="admin1", password="pass12345")
        self.admin.groups.add(self.admin_group)

        self.user = User.objects.create_user(username="user1", password="pass12345")
        self.user.groups.add(self.user_group)

        self.room = Room.objects.create(name="Lab 1", floor=1)
        self.device = Device.objects.create(name="Meter 1", room=self.room, status=Device.Status.ONLINE)
        self.device.assigned_users.add(self.user)

    def test_user_can_list_assigned_devices_only(self):
        other = Device.objects.create(name="Other", status=Device.Status.ONLINE)
        c = APIClient()
        c.force_login(self.user)
        res = c.get("/api/devices/")
        self.assertEqual(res.status_code, 200)
        ids = [d["id"] for d in res.json().get("results", res.json())]
        self.assertIn(self.device.id, ids)
        self.assertNotIn(other.id, ids)

    def test_user_cannot_create_device(self):
        c = APIClient()
        c.force_login(self.user)
        res = c.post("/api/devices/", {"name": "X", "device_type": "OTHER", "status": "OFFLINE"}, format="json")
        self.assertIn(res.status_code, [403, 401])

    def test_admin_can_create_device(self):
        c = APIClient()
        c.force_login(self.admin)
        res = c.post("/api/devices/", {"name": "X", "device_type": "OTHER", "status": "OFFLINE"}, format="json")
        self.assertEqual(res.status_code, 201)


class IngestAndAnalyticsTests(TestCase):
    def setUp(self):
        self.room = Room.objects.create(name="Floor1", floor=1)
        self.device = Device.objects.create(name="Sensor 1", room=self.room, status=Device.Status.ONLINE)
        self.alert = Alert.objects.create(alert_type=Alert.AlertType.ENERGY, threshold=2.0, severity=Alert.Severity.HIGH, is_active=True)

    @override_settings(DEBUG=False)
    def test_ingest_requires_token_when_configured(self):
        os.environ["INGEST_TOKEN"] = "secret"
        c = APIClient()
        payload = {
            "device": self.device.id,
            "temperature_c": 25.0,
            "humidity_pct": 55.0,
            "air_quality_index": 80,
            "water_usage_lpm": 1.0,
            "energy_kw": 3.5,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        res = c.post("/api/ingest/", payload, format="json")
        self.assertEqual(res.status_code, 401)
        res = c.post("/api/ingest/", payload, format="json", HTTP_X_INGEST_TOKEN="secret")
        self.assertEqual(res.status_code, 201)
        self.assertTrue(SensorData.objects.exists())
        self.assertTrue(AlertEvent.objects.exists())

