from decimal import Decimal

from django.utils import timezone

from sensors.models import SensorData

from .models import Alert, AlertEvent


def _metric_value(alert_type: str, data: SensorData) -> Decimal:
    if alert_type == Alert.AlertType.TEMPERATURE:
        return Decimal(data.temperature_c)
    if alert_type == Alert.AlertType.HUMIDITY:
        return Decimal(data.humidity_pct)
    if alert_type == Alert.AlertType.AIR_QUALITY:
        return Decimal(data.air_quality_index)
    if alert_type == Alert.AlertType.ENERGY:
        return Decimal(data.energy_kw)
    if alert_type == Alert.AlertType.WATER:
        return Decimal(data.water_usage_lpm)
    return Decimal("0")


def evaluate_alerts(sensor: SensorData) -> list[AlertEvent]:
    """
    Creates AlertEvent rows for any active alerts breached by this sensor data.
    This is intentionally simple and synchronous for a university project demo.
    """
    events: list[AlertEvent] = []
    active_alerts = Alert.objects.filter(is_active=True)
    for alert in active_alerts:
        value = _metric_value(alert.alert_type, sensor)
        if value >= alert.threshold:
            events.append(
                AlertEvent.objects.create(
                    alert=alert,
                    device=sensor.device,
                    measured_value=value,
                    threshold=alert.threshold,
                    triggered_at=sensor.timestamp or timezone.now(),
                )
            )
    return events

