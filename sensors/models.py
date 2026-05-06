from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from devices.models import Device


class SensorData(models.Model):
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="sensor_data")
    temperature_c = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(-50), MaxValueValidator(100)])
    humidity_pct = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0), MaxValueValidator(100)])
    air_quality_index = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(500)])
    water_usage_lpm = models.DecimalField(max_digits=7, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    energy_kw = models.DecimalField(max_digits=7, decimal_places=3, default=0, validators=[MinValueValidator(0)])
    timestamp = models.DateTimeField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["device", "-timestamp"]),
            models.Index(fields=["-timestamp"]),
        ]

    def __str__(self) -> str:
        return f"{self.device} @ {self.timestamp}"
