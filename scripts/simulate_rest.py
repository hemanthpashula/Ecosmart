import os
import random
import time
from datetime import datetime, timezone

import requests


def rand_float(a, b, digits=2):
    return round(random.uniform(a, b), digits)


def main():
    base_url = os.getenv("ECOSMART_API_BASE", "http://localhost:8000")
    device_id = int(os.getenv("ECOSMART_DEVICE_ID", "1"))
    ingest_token = os.getenv("INGEST_TOKEN", "")
    interval = float(os.getenv("ECOSMART_INTERVAL_SECONDS", "3"))

    url = f"{base_url.rstrip('/')}/api/ingest/"
    headers = {"Content-Type": "application/json"}
    if ingest_token:
        headers["X-INGEST-TOKEN"] = ingest_token

    while True:
        payload = {
            "device": device_id,
            "temperature_c": rand_float(18, 32),
            "humidity_pct": rand_float(35, 75),
            "air_quality_index": random.randint(10, 180),
            "water_usage_lpm": rand_float(0, 4),
            "energy_kw": rand_float(0.2, 8, digits=3),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        r = requests.post(url, json=payload, headers=headers, timeout=10)
        print(r.status_code, r.text.strip())
        time.sleep(interval)


if __name__ == "__main__":
    main()

