from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.landing, name="landing"),
    path("dashboard/", views.home, name="home"),
    path("kpis/", views.kpis, name="kpis"),
    path("timeseries/", views.timeseries, name="timeseries"),
    path("insights/", views.insights, name="insights"),
    path("admin-stats/", views.admin_stats, name="admin_stats"),
    path("toggle-theme/", views.toggle_theme, name="toggle_theme"),
]

