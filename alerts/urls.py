from django.urls import path

from . import views

app_name = "alerts"

urlpatterns = [
    path("", views.AlertListView.as_view(), name="list"),
    path("create/", views.AlertCreateView.as_view(), name="create"),
    path("<int:pk>/edit/", views.AlertUpdateView.as_view(), name="edit"),
    path("<int:pk>/delete/", views.AlertDeleteView.as_view(), name="delete"),
]

