import json
import os
import time

import paho.mqtt.client as mqtt
from django.core.management.base import BaseCommand
from django.utils import timezone

from devices.models import Device
from sensors.models import SensorData


class Command(BaseCommand):
    help = "Listen to MQTT telemetry and store it as SensorData."

    def handle(self, *args, **options):
        broker_host = os.getenv("MQTT_BROKER_HOST", "localhost")
        broker_port = int(os.getenv("MQTT_BROKER_PORT", "1883"))
        topic = os.getenv("MQTT_TELEMETRY_TOPIC", "ecosmart/telemetry")

        self.stdout.write(self.style.SUCCESS(f"Connecting to MQTT {broker_host}:{broker_port} topic={topic}"))

        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

        def on_connect(c, userdata, flags, reason_code, properties):
            if reason_code == 0:
                self.stdout.write(self.style.SUCCESS("MQTT connected"))
                c.subscribe(topic)
            else:
                self.stderr.write(f"MQTT connect failed: {reason_code}")

        def on_message(c, userdata, msg):
            try:
                payload = json.loads(msg.payload.decode("utf-8"))
                device_id = payload["device_id"]
                timestamp = payload.get("timestamp")
                ts = timezone.now() if not timestamp else timezone.datetime.fromisoformat(timestamp)
                if timezone.is_naive(ts):
                    ts = timezone.make_aware(ts, timezone.get_current_timezone())

                device = Device.objects.get(pk=device_id)
                SensorData.objects.create(
                    device=device,
                    temperature_c=payload["temperature_c"],
                    humidity_pct=payload["humidity_pct"],
                    air_quality_index=payload["air_quality_index"],
                    water_usage_lpm=payload.get("water_usage_lpm", 0),
                    energy_kw=payload.get("energy_kw", 0),
                    timestamp=ts,
                )
                device.mark_active()
                device.save(update_fields=["last_active", "status"])
            except Exception as e:
                self.stderr.write(f"Bad telemetry: {e}")

        client.on_connect = on_connect
        client.on_message = on_message

        client.connect(broker_host, broker_port, keepalive=60)
        client.loop_start()

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stdout.write("Stopping...")
        finally:
            client.loop_stop()
            client.disconnect()

