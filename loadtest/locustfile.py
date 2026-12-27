"""Load test for the telemetry API. See the README for how to run it."""

import os
import random

from locust import HttpUser, constant, task

BULK = int(os.environ.get("BULK_SIZE", "0"))


def reading() -> dict:
    return {
        "device_id": f"device-{random.randint(1, 100)}",
        "sensor_type": random.choice(["temperature", "pressure", "vibration"]),
        "value": round(random.uniform(0, 100), 2),
        "unit": "raw",
    }


class Device(HttpUser):
    """Sends readings as fast as the API answers: one at a time, or BULK_SIZE per request."""

    wait_time = constant(0)

    @task
    def send(self) -> None:
        if not BULK:
            self.client.post("/readings/", json=reading(), name="single")
            return
        body = {"readings": [reading() for _ in range(BULK)]}
        with self.client.post("/readings/bulk", json=body, name="bulk", catch_response=True) as r:
            # The API answers 207 even when some readings failed to save.
            if r.status_code != 207 or r.json()["total_saved"] != BULK:
                r.failure(f"{r.status_code}: not every reading was saved")
