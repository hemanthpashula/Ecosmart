from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Room(TimeStampedModel):
    name = models.CharField(max_length=120)
    floor = models.IntegerField(default=0)

    def __str__(self) -> str:
        return f"{self.name} (Floor {self.floor})"


class Device(TimeStampedModel):
    class DeviceType(models.TextChoices):
        HVAC = "HVAC", "HVAC"
        LIGHTING = "LIGHTING", "Lighting"
        METER = "METER", "Energy Meter"
        WATER = "WATER", "Water Meter"
        AIR = "AIR", "Air Sensor"
        OTHER = "OTHER", "Other"

    class Status(models.TextChoices):
        ONLINE = "ONLINE", "Online"
        OFFLINE = "OFFLINE", "Offline"
        ON = "ON", "On"
        OFF = "OFF", "Off"
        ECO = "ECO", "Eco mode"

    name = models.CharField(max_length=160)
    device_type = models.CharField(max_length=24, choices=DeviceType.choices, default=DeviceType.OTHER)
    location = models.CharField(max_length=160, blank=True)
    room = models.ForeignKey(Room, on_delete=models.SET_NULL, null=True, blank=True, related_name="devices")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.OFFLINE)
    last_active = models.DateTimeField(null=True, blank=True)
    power_consumption_watts = models.DecimalField(
        max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)]
    )

    assigned_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL, blank=True, related_name="assigned_devices"
    )

    def mark_active(self):
        self.last_active = timezone.now()
        if self.status == self.Status.OFFLINE:
            self.status = self.Status.ONLINE

    def __str__(self) -> str:
        return self.name


class CommandLog(TimeStampedModel):
    class Command(models.TextChoices):
        TURN_ON = "TURN_ON", "Turn ON"
        TURN_OFF = "TURN_OFF", "Turn OFF"
        RESET_SENSOR = "RESET_SENSOR", "Reset sensor"
        ECO_MODE = "ECO_MODE", "Activate eco mode"

    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="command_logs")
    command = models.CharField(max_length=24, choices=Command.choices)
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="command_requests"
    )
    success = models.BooleanField(default=False)
    message = models.CharField(max_length=300, blank=True)

    def __str__(self) -> str:
        return f"{self.device} · {self.command} · {'OK' if self.success else 'FAIL'}"
