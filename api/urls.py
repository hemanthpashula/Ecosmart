from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

app_name = "api"

router = DefaultRouter()
router.register(r"rooms", views.RoomViewSet, basename="room")
router.register(r"devices", views.DeviceViewSet, basename="device")
router.register(r"sensors", views.SensorDataViewSet, basename="sensordata")
router.register(r"alerts", views.AlertViewSet, basename="alert")
router.register(r"command-logs", views.CommandLogViewSet, basename="commandlog")
router.register(r"users", views.UserViewSet, basename="user")

urlpatterns = [
    path("health/", views.health, name="health"),
    path("health/db/", views.health_db, name="health_db"),
    path("ingest/", views.ingest_sensor_data, name="ingest"),
    path("devices/<int:device_id>/command/", views.send_device_command, name="send_command"),
    path("", include(router.urls)),
]

