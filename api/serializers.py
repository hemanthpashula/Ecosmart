from django.contrib.auth.models import User
from rest_framework import serializers

from alerts.models import Alert
from devices.models import CommandLog, Device, Room
from sensors.models import SensorData


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "is_active")


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ("id", "name", "floor", "created_at", "updated_at")


class DeviceSerializer(serializers.ModelSerializer):
    room_name = serializers.CharField(source="room.name", read_only=True)

    class Meta:
        model = Device
        fields = (
            "id",
            "name",
            "device_type",
            "location",
            "room",
            "room_name",
            "status",
            "last_active",
            "power_consumption_watts",
            "assigned_users",
            "created_at",
            "updated_at",
        )


class SensorDataSerializer(serializers.ModelSerializer):
    device_name = serializers.CharField(source="device.name", read_only=True)

    class Meta:
        model = SensorData
        fields = (
            "id",
            "device",
            "device_name",
            "temperature_c",
            "humidity_pct",
            "air_quality_index",
            "water_usage_lpm",
            "energy_kw",
            "timestamp",
            "created_at",
        )


class AlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = Alert
        fields = ("id", "alert_type", "threshold", "severity", "is_active", "created_at")


class CommandLogSerializer(serializers.ModelSerializer):
    device_name = serializers.CharField(source="device.name", read_only=True)
    requested_by_username = serializers.CharField(source="requested_by.username", read_only=True)

    class Meta:
        model = CommandLog
        fields = ("id", "device", "device_name", "command", "requested_by", "requested_by_username", "success", "message", "created_at")

