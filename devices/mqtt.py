import json
import os

import paho.mqtt.client as mqtt


def publish_command(device_id: int, command: str) -> None:
    broker_host = os.getenv("MQTT_BROKER_HOST", "localhost")
    broker_port = int(os.getenv("MQTT_BROKER_PORT", "1883"))
    topic = os.getenv("MQTT_COMMAND_TOPIC", "ecosmart/commands")

    payload = json.dumps({"device_id": device_id, "command": command})
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.connect(broker_host, broker_port, keepalive=30)
    client.publish(topic, payload=payload, qos=0, retain=False)
    client.disconnect()

