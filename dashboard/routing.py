from django.urls import path

from . import ws_consumers

websocket_urlpatterns = [
    path("ws/dashboard/", ws_consumers.DashboardConsumer.as_asgi()),
]

