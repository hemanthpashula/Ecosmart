from django.contrib import admin

from .models import CommandLog, Device, Room


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ("name", "floor", "created_at")
    search_fields = ("name",)
    list_filter = ("floor",)


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ("name", "device_type", "status", "room", "power_consumption_watts", "last_active", "updated_at")
    list_filter = ("device_type", "status", "room")
    search_fields = ("name", "location")
    filter_horizontal = ("assigned_users",)


@admin.register(CommandLog)
class CommandLogAdmin(admin.ModelAdmin):
    list_display = ("device", "command", "success", "requested_by", "created_at")
    list_filter = ("command", "success", "created_at")
    search_fields = ("device__name", "message", "requested_by__username")
