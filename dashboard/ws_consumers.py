import json

from channels.generic.websocket import AsyncJsonWebsocketConsumer


class DashboardConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        if not self.scope.get("user") or not self.scope["user"].is_authenticated:
            await self.close(code=4401)
            return

        await self.channel_layer.group_add("dashboard", self.channel_name)
        await self.accept()
        await self.send_json({"type": "hello", "message": "connected"})

    async def disconnect(self, code):
        await self.channel_layer.group_discard("dashboard", self.channel_name)

    async def dashboard_event(self, event):
        # event: {"type":"dashboard.event", "payload":{...}}
        await self.send_json(event.get("payload", {}))

