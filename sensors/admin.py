from django.contrib import admin

from .models import SensorData


@admin.register(SensorData)
class SensorDataAdmin(admin.ModelAdmin):
    list_display = (
        "device",
        "temperature_c",
        "humidity_pct",
        "air_quality_index",
        "energy_kw",
        "water_usage_lpm",
        "timestamp",
    )
    list_filter = ("device", "timestamp")
    search_fields = ("device__name",)
