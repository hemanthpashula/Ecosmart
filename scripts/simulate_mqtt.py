import json
import os
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt


def rand_float(a, b, digits=2):
    return round(random.uniform(a, b), digits)


def main():
    broker_host = os.getenv("MQTT_BROKER_HOST", "localhost")
    broker_port = int(os.getenv("MQTT_BROKER_PORT", "1883"))
    topic = os.getenv("MQTT_TELEMETRY_TOPIC", "ecosmart/telemetry")
    device_id = int(os.getenv("ECOSMART_DEVICE_ID", "1"))
    interval = float(os.getenv("ECOSMART_INTERVAL_SECONDS", "3"))

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.connect(broker_host, broker_port, keepalive=30)

    while True:
        payload = {
            "device_id": device_id,
            "temperature_c": rand_float(18, 32),
            "humidity_pct": rand_float(35, 75),
            "air_quality_index": random.randint(10, 180),
            "water_usage_lpm": rand_float(0, 4),
            "energy_kw": rand_float(0.2, 8, digits=3),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        client.publish(topic, json.dumps(payload), qos=0, retain=False)
        print("published", payload)
        time.sleep(interval)


if __name__ == "__main__":
    main()

