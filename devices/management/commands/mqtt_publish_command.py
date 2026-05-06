import os

from django.core.management.base import BaseCommand

from devices.mqtt import publish_command


class Command(BaseCommand):
    help = "Publish a device command to MQTT."

    def add_arguments(self, parser):
        parser.add_argument("--device-id", type=int, required=True)
        parser.add_argument("--command", type=str, required=True)

    def handle(self, *args, **options):
        if os.getenv("MQTT_BROKER_HOST") is None:
            self.stdout.write("MQTT_BROKER_HOST not set; using defaults.")

        publish_command(device_id=options["device_id"], command=options["command"])
        self.stdout.write(self.style.SUCCESS("Published."))

