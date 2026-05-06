from django.urls import path

from . import views

app_name = "sensors"

urlpatterns = [
    path("logs/", views.SensorLogListView.as_view(), name="logs"),
    path("logs/export.csv", views.export_csv, name="export_csv"),
    path("logs/export.pdf", views.export_pdf, name="export_pdf"),
]

