import json
import threading
import time
from datetime import datetime
from config import CLOUD_UPLOAD_ENABLED, CLOUD_API_URL, CLOUD_API_KEY


class CloudUploader:
    def __init__(self, api_url=CLOUD_API_URL, api_key=CLOUD_API_KEY):
        self.api_url = api_url
        self.api_key = api_key
        self.enabled = CLOUD_UPLOAD_ENABLED
        self._queue = []
        self._running = False
        self._thread = None

        if self.enabled:
            self.start()

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._upload_loop, daemon=True)
        self._thread.start()

    def _upload_loop(self):
        while self._running:
            if self._queue:
                batch = self._queue[:10]
                self._queue = self._queue[10:]
                self._send_batch(batch)
            time.sleep(5)

    def _send_batch(self, batch):
        try:
            import requests
            payload = {
                "device_id": "road_detector_001",
                "timestamp": datetime.now().isoformat(),
                "detections": batch
            }
            headers = {"Content-Type": "application/json"}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            resp = requests.post(self.api_url, json=payload, headers=headers, timeout=10)
            return resp.status_code == 200
        except ImportError:
            pass
        except Exception:
            pass
        return False

    def queue_detection(self, detection):
        if not self.enabled:
            return
        self._queue.append({
            "timestamp": datetime.now().isoformat(),
            "class_name": detection.get("class_name"),
            "confidence": detection.get("confidence"),
            "bbox": detection.get("bbox")
        })

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)
