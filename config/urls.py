from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

admin.site.site_header = "EcoSmart Admin"
admin.site.site_title = "EcoSmart Admin"
admin.site.index_title = "Administration"

urlpatterns = [
    path('admin/', admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include(("dashboard.urls", "dashboard"), namespace="dashboard")),
    path("users/", include(("users.urls", "users"), namespace="users")),
    path("devices/", include(("devices.urls", "devices"), namespace="devices")),
    path("sensors/", include(("sensors.urls", "sensors"), namespace="sensors")),
    path("alerts/", include(("alerts.urls", "alerts"), namespace="alerts")),
    path("api/", include(("api.urls", "api"), namespace="api")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
