from django.contrib import admin

from .models import Alert, AlertEvent


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ("alert_type", "threshold", "severity", "is_active", "created_at")
    list_filter = ("alert_type", "severity", "is_active", "created_at")
    search_fields = ("alert_type",)


@admin.register(AlertEvent)
class AlertEventAdmin(admin.ModelAdmin):
    list_display = ("alert", "device", "measured_value", "threshold", "triggered_at", "is_acknowledged")
    list_filter = ("alert__alert_type", "alert__severity", "is_acknowledged", "triggered_at")
    search_fields = ("device__name",)
