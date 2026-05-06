from django.urls import path

from . import views

app_name = "devices"

urlpatterns = [
    path("", views.DeviceListView.as_view(), name="list"),
    path("<int:pk>/", views.DeviceDetailView.as_view(), name="detail"),
    path("create/", views.DeviceCreateView.as_view(), name="create"),
    path("<int:pk>/edit/", views.DeviceUpdateView.as_view(), name="edit"),
    path("<int:pk>/delete/", views.DeviceDeleteView.as_view(), name="delete"),

    path("rooms/", views.RoomListView.as_view(), name="rooms"),
    path("rooms/create/", views.RoomCreateView.as_view(), name="room_create"),
    path("rooms/<int:pk>/edit/", views.RoomUpdateView.as_view(), name="room_edit"),
    path("rooms/<int:pk>/delete/", views.RoomDeleteView.as_view(), name="room_delete"),
]

