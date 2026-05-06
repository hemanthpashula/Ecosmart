from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone

from devices.models import Device
from devices.models import CommandLog
from sensors.models import SensorData
from alerts.models import AlertEvent
from users.permissions import is_admin


def landing(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")
    return render(request, "public/home.html")


@login_required
def home(request):
    return render(request, "dashboard/home.html")


@login_required
def kpis(request):
    now = timezone.now()
    # Restrict data visibility for non-admins: only assigned devices.
    device_qs = Device.objects.all()
    if not is_admin(request.user):
        device_qs = device_qs.filter(assigned_users=request.user)
    device_ids = list(device_qs.values_list("id", flat=True))

    latest = SensorData.objects.filter(device_id__in=device_ids).order_by("-timestamp").first() if device_ids else None

    devices_total = device_qs.count()
    devices_online = device_qs.filter(status__in=[Device.Status.ONLINE, Device.Status.ON, Device.Status.ECO]).count()

    last_15m = now - timezone.timedelta(minutes=15)
    aggregates = SensorData.objects.filter(timestamp__gte=last_15m, device_id__in=device_ids).aggregate(
        avg_temp=Avg("temperature_c"),
        avg_humidity=Avg("humidity_pct"),
        avg_air=Avg("air_quality_index"),
        avg_energy=Avg("energy_kw"),
        avg_water=Avg("water_usage_lpm"),
        samples=Count("id"),
    )

    data = {
        "timestamp": now.isoformat(),
        "temperature": float(aggregates["avg_temp"] or (latest.temperature_c if latest else 0)),
        "humidity": float(aggregates["avg_humidity"] or (latest.humidity_pct if latest else 0)),
        "air_quality": int(aggregates["avg_air"] or (latest.air_quality_index if latest else 0)),
        "energy_kw": float(aggregates["avg_energy"] or (latest.energy_kw if latest else 0)),
        "water_lpm": float(aggregates["avg_water"] or (latest.water_usage_lpm if latest else 0)),
        "devices_online": devices_online,
        "devices_total": devices_total,
        "samples_15m": aggregates["samples"],
    }
    return JsonResponse(data)


@login_required
def toggle_theme(request):
    if request.method == "POST":
        request.session["theme"] = "dark" if request.session.get("theme") != "dark" else "light"
    return redirect("dashboard:home")


@login_required
def timeseries(request):
    """
    Lightweight timeseries endpoint for charts.
    Query params:
      - minutes: lookback window (default 60)
    """
    now = timezone.now()
    minutes = int(request.GET.get("minutes", "60") or "60")
    minutes = max(5, min(minutes, 24 * 60))
    start = now - timezone.timedelta(minutes=minutes)

    device_qs = Device.objects.all()
    if not is_admin(request.user):
        device_qs = device_qs.filter(assigned_users=request.user)
    device_ids = list(device_qs.values_list("id", flat=True))
    if not device_ids:
        return JsonResponse({"start": start.isoformat(), "end": now.isoformat(), "points": []})

    qs = (
        SensorData.objects.filter(timestamp__gte=start, device_id__in=device_ids)
        .order_by("timestamp")
        .values("timestamp", "temperature_c", "energy_kw", "water_usage_lpm", "air_quality_index")[:2000]
    )
    points = [
        {
            "t": row["timestamp"].isoformat(),
            "temp": float(row["temperature_c"]),
            "energy": float(row["energy_kw"]),
            "water": float(row["water_usage_lpm"]),
            "air": int(row["air_quality_index"]),
        }
        for row in qs
    ]

    return JsonResponse({"start": start.isoformat(), "end": now.isoformat(), "points": points})


@login_required
def insights(request):
    """
    Simple sustainability insights:
    - sustainability score (0-100)
    - abnormal temperature detection
    - recent alert events count
    """
    now = timezone.now()
    device_qs = Device.objects.all()
    if not is_admin(request.user):
        device_qs = device_qs.filter(assigned_users=request.user)
    device_ids = list(device_qs.values_list("id", flat=True))

    latest = SensorData.objects.filter(device_id__in=device_ids).order_by("-timestamp").first() if device_ids else None
    if latest is None:
        return JsonResponse({"score": 0, "recommendations": [], "recent_alerts": 0})

    temp = float(latest.temperature_c)
    energy = float(latest.energy_kw)
    aqi = int(latest.air_quality_index)
    water = float(latest.water_usage_lpm)

    # Heuristic scoring (demo-friendly)
    score = 100
    score -= min(40, max(0, (energy - 2.0) * 10))  # penalize high energy usage
    score -= min(30, max(0, (aqi - 50) * 0.2))     # penalize poor air quality
    score -= min(20, max(0, abs(temp - 24.0) * 3)) # penalize uncomfortable temp
    score -= min(10, max(0, (water - 1.0) * 2))    # penalize high water flow
    score = int(max(0, min(100, round(score))))

    recs = []
    if energy > 4.0:
        recs.append("High energy usage detected — consider enabling Eco mode on non-critical devices.")
    if aqi > 120:
        recs.append("Air quality is poor — check ventilation or filters.")
    if temp > 28 or temp < 18:
        recs.append("Abnormal temperature — verify HVAC or sensor calibration.")
    if water > 3.0:
        recs.append("High water flow — inspect leaks or optimize usage schedules.")
    if not recs:
        recs.append("System operating efficiently. Keep monitoring for anomalies.")

    recent_alerts_qs = AlertEvent.objects.filter(triggered_at__gte=now - timezone.timedelta(hours=24))
    if not is_admin(request.user):
        recent_alerts_qs = recent_alerts_qs.filter(device_id__in=device_ids)
    recent_alerts = recent_alerts_qs.count()
    return JsonResponse({"score": score, "recommendations": recs[:3], "recent_alerts": recent_alerts})


@login_required
def admin_stats(request):
    if not is_admin(request.user):
        return redirect("dashboard:home")

    now = timezone.now()
    last_24h = now - timezone.timedelta(hours=24)
    ctx = {
        "devices_total": Device.objects.count(),
        "devices_online": Device.objects.filter(status__in=[Device.Status.ONLINE, Device.Status.ON, Device.Status.ECO]).count(),
        "sensor_rows_24h": SensorData.objects.filter(timestamp__gte=last_24h).count(),
        "alerts_triggered_24h": AlertEvent.objects.filter(triggered_at__gte=last_24h).count(),
        "recent_alert_events": AlertEvent.objects.select_related("alert", "device").all()[:10],
        "recent_commands": CommandLog.objects.select_related("device", "requested_by").all()[:10],
    }
    return render(request, "dashboard/admin_stats.html", ctx)
