from django.core.validators import MinValueValidator
from django.db import models

from devices.models import Device


class Alert(models.Model):
    class AlertType(models.TextChoices):
        TEMPERATURE = "TEMPERATURE", "Temperature"
        HUMIDITY = "HUMIDITY", "Humidity"
        AIR_QUALITY = "AIR_QUALITY", "Air quality"
        ENERGY = "ENERGY", "Energy"
        WATER = "WATER", "Water"

    class Severity(models.TextChoices):
        LOW = "LOW", "Low"
        MEDIUM = "MEDIUM", "Medium"
        HIGH = "HIGH", "High"
        CRITICAL = "CRITICAL", "Critical"

    alert_type = models.CharField(max_length=24, choices=AlertType.choices)
    threshold = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    severity = models.CharField(max_length=12, choices=Severity.choices, default=Severity.MEDIUM)
    created_at = models.DateTimeField(auto_now_add=True)

    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f"{self.alert_type} ≥ {self.threshold} ({self.severity})"


class AlertEvent(models.Model):
    """
    A triggered alert instance based on incoming telemetry.
    This is additive (does not change existing Alert behavior).
    """

    alert = models.ForeignKey(Alert, on_delete=models.CASCADE, related_name="events")
    device = models.ForeignKey(Device, on_delete=models.SET_NULL, null=True, blank=True, related_name="alert_events")

    measured_value = models.DecimalField(max_digits=12, decimal_places=3)
    threshold = models.DecimalField(max_digits=12, decimal_places=3)
    triggered_at = models.DateTimeField()

    is_acknowledged = models.BooleanField(default=False)
    acknowledged_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-triggered_at"]
        indexes = [
            models.Index(fields=["-triggered_at"]),
            models.Index(fields=["alert", "-triggered_at"]),
            models.Index(fields=["device", "-triggered_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.alert} · {self.device or 'N/A'} · {self.triggered_at}"
