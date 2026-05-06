import csv

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse
from django.utils import timezone
from django.views.generic import ListView

from devices.models import Device
from users.permissions import is_admin

from .models import SensorData
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas


class SensorLogListView(LoginRequiredMixin, ListView):
    model = SensorData
    template_name = "sensors/logs.html"
    context_object_name = "logs"
    paginate_by = 20

    def get_queryset(self):
        qs = SensorData.objects.select_related("device").order_by("-timestamp")
        if not is_admin(self.request.user):
            qs = qs.filter(device__assigned_users=self.request.user)

        q = (self.request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(Q(device__name__icontains=q))

        device_id = (self.request.GET.get("device") or "").strip()
        if device_id.isdigit():
            qs = qs.filter(device_id=int(device_id))

        since = (self.request.GET.get("since") or "").strip()
        if since:
            try:
                since_dt = timezone.datetime.fromisoformat(since)
                if timezone.is_naive(since_dt):
                    since_dt = timezone.make_aware(since_dt, timezone.get_current_timezone())
                qs = qs.filter(timestamp__gte=since_dt)
            except ValueError:
                pass
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = (self.request.GET.get("q") or "").strip()
        ctx["device_filter"] = (self.request.GET.get("device") or "").strip()
        ctx["since"] = (self.request.GET.get("since") or "").strip()
        devices_qs = Device.objects.order_by("name")
        if not is_admin(self.request.user):
            devices_qs = devices_qs.filter(assigned_users=self.request.user)
        ctx["devices"] = devices_qs
        return ctx


def export_csv(request):
    if not request.user.is_authenticated:
        return HttpResponse(status=401)

    qs = SensorData.objects.select_related("device").order_by("-timestamp")[:5000]
    if not is_admin(request.user):
        qs = qs.filter(device__assigned_users=request.user)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="sensor_logs.csv"'
    writer = csv.writer(response)
    writer.writerow(["device", "timestamp", "temperature_c", "humidity_pct", "air_quality_index", "energy_kw", "water_usage_lpm"])
    for row in qs:
        writer.writerow(
            [
                row.device.name,
                row.timestamp.isoformat(),
                row.temperature_c,
                row.humidity_pct,
                row.air_quality_index,
                row.energy_kw,
                row.water_usage_lpm,
            ]
        )
    return response


def export_pdf(request):
    if not request.user.is_authenticated:
        return HttpResponse(status=401)

    qs = SensorData.objects.select_related("device").order_by("-timestamp")[:200]
    if not is_admin(request.user):
        qs = qs.filter(device__assigned_users=request.user)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="ecosmart_sensor_report.pdf"'

    c = canvas.Canvas(response, pagesize=letter)
    width, height = letter
    x = 0.75 * inch
    y = height - 0.8 * inch

    c.setFont("Helvetica-Bold", 14)
    c.drawString(x, y, "EcoSmart Sensor Report")
    y -= 0.3 * inch
    c.setFont("Helvetica", 9)
    c.drawString(x, y, f"Generated: {timezone.now().isoformat()}")
    y -= 0.35 * inch

    c.setFont("Helvetica-Bold", 9)
    c.drawString(x, y, "Timestamp")
    c.drawString(x + 1.8 * inch, y, "Device")
    c.drawString(x + 3.6 * inch, y, "Temp")
    c.drawString(x + 4.3 * inch, y, "Hum")
    c.drawString(x + 5.0 * inch, y, "AQI")
    c.drawString(x + 5.6 * inch, y, "kW")
    y -= 0.18 * inch
    c.line(x, y, width - x, y)
    y -= 0.18 * inch

    c.setFont("Helvetica", 8.5)
    for row in qs:
        if y < 0.9 * inch:
            c.showPage()
            y = height - 0.9 * inch
            c.setFont("Helvetica", 8.5)

        c.drawString(x, y, row.timestamp.strftime("%Y-%m-%d %H:%M"))
        c.drawString(x + 1.8 * inch, y, row.device.name[:26])
        c.drawRightString(x + 4.0 * inch, y, f"{row.temperature_c}")
        c.drawRightString(x + 4.7 * inch, y, f"{row.humidity_pct}")
        c.drawRightString(x + 5.35 * inch, y, f"{row.air_quality_index}")
        c.drawRightString(x + 6.1 * inch, y, f"{row.energy_kw}")
        y -= 0.16 * inch

    c.showPage()
    c.save()
    return response

