import os

from django.http import JsonResponse
from django.db import connection
from django.utils import timezone
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from alerts.models import Alert
from alerts.services import evaluate_alerts
from devices.models import CommandLog, Device, Room
from devices.mqtt import publish_command
from sensors.models import SensorData

from .permissions import IsAdminGroup
from .serializers import (
    AlertSerializer,
    CommandLogSerializer,
    DeviceSerializer,
    RoomSerializer,
    SensorDataSerializer,
    UserSerializer,
)

from django.contrib.auth.models import User

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django_ratelimit.decorators import ratelimit


def health(request):
    return JsonResponse({"status": "ok"})


def health_db(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1;")
            cursor.fetchone()
        return JsonResponse({"status": "ok", "db": "ok"})
    except Exception as e:
        return JsonResponse({"status": "degraded", "db": "error", "detail": str(e)}, status=503)


class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.order_by("floor", "name")
    serializer_class = RoomSerializer
    permission_classes = [IsAuthenticated, IsAdminGroup]


class DeviceViewSet(viewsets.ModelViewSet):
    serializer_class = DeviceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Device.objects.select_related("room").prefetch_related("assigned_users").order_by("name")
        u = self.request.user
        if u.is_superuser or u.groups.filter(name="Admin").exists():
            return qs
        return qs.filter(assigned_users=u)

    def get_permissions(self):
        # Only admins can mutate devices.
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsAdminGroup()]
        return super().get_permissions()


class SensorDataViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SensorDataSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = SensorData.objects.select_related("device").order_by("-timestamp")
        u = self.request.user
        if u.is_superuser or u.groups.filter(name="Admin").exists():
            return qs
        return qs.filter(device__assigned_users=u)


class AlertViewSet(viewsets.ModelViewSet):
    queryset = Alert.objects.order_by("-created_at")
    serializer_class = AlertSerializer
    permission_classes = [IsAuthenticated, IsAdminGroup]


class CommandLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CommandLog.objects.select_related("device", "requested_by").order_by("-created_at")
    serializer_class = CommandLogSerializer
    permission_classes = [IsAuthenticated, IsAdminGroup]


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.order_by("username")
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsAdminGroup]


@api_view(["POST"])
@permission_classes([AllowAny])
@ratelimit(key="ip", rate="30/m", block=True)
def ingest_sensor_data(request):
    """
    Sensor telemetry ingestion endpoint for simulators / edge devices.
    Secured by a shared token header to keep the demo simple.
    """
    expected = os.getenv("INGEST_TOKEN", "")
    if expected:
        provided = request.headers.get("X-INGEST-TOKEN", "")
        if provided != expected:
            return Response({"detail": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

    serializer = SensorDataSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    obj: SensorData = serializer.save()
    # Mark device active
    obj.device.mark_active()
    obj.device.save(update_fields=["last_active", "status"])

    # Smart analytics: create alert events for breached thresholds
    try:
        alert_events = evaluate_alerts(obj)
    except Exception:
        alert_events = []

    # Broadcast lightweight event for live dashboards (WebSocket)
    channel_layer = get_channel_layer()
    if channel_layer is not None:
        async_to_sync(channel_layer.group_send)(
            "dashboard",
            {
                "type": "dashboard.event",
                "payload": {
                    "type": "sensor",
                    "device_id": obj.device_id,
                    "timestamp": obj.timestamp.isoformat(),
                    "temperature": float(obj.temperature_c),
                    "humidity": float(obj.humidity_pct),
                    "air_quality": int(obj.air_quality_index),
                    "energy_kw": float(obj.energy_kw),
                    "water_lpm": float(obj.water_usage_lpm),
                    "alerts_triggered": len(alert_events),
                },
            },
        )
    return Response({"id": obj.id, "timestamp": obj.timestamp.isoformat()}, status=status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([IsAuthenticated, IsAdminGroup])
def send_device_command(request, device_id: int):
    device = Device.objects.get(pk=device_id)
    command = request.data.get("command")
    if command not in dict(CommandLog.Command.choices):
        return Response({"detail": "Invalid command"}, status=status.HTTP_400_BAD_REQUEST)

    mqtt_enabled = os.getenv("MQTT_ENABLE_COMMANDS", "false").lower() == "true"
    if mqtt_enabled:
        try:
            publish_command(device_id=device.id, command=command)
        except Exception as e:
            return Response({"detail": f"MQTT publish failed: {e}"}, status=status.HTTP_502_BAD_GATEWAY)

    log = CommandLog.objects.create(
        device=device,
        command=command,
        requested_by=request.user,
        success=True,
        message=f"Command accepted at {timezone.now().isoformat()}",
    )
    return Response({"id": log.id, "status": "queued"}, status=status.HTTP_201_CREATED)
