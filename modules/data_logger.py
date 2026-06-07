import csv
import json
import os
from datetime import datetime
from config import CSV_LOG_PATH, LOG_TO_CSV


class DataLogger:
    def __init__(self, csv_path=CSV_LOG_PATH):
        self.csv_path = csv_path
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._records = []

        if LOG_TO_CSV:
            os.makedirs(os.path.dirname(self.csv_path), exist_ok=True)
            self._init_csv()

    def _init_csv(self):
        exists = os.path.exists(self.csv_path)
        with open(self.csv_path, "a", newline="") as f:
            writer = csv.writer(f)
            if not exists:
                writer.writerow([
                    "timestamp", "session_id", "class_name",
                    "confidence", "depth_cm",
                    "latitude", "longitude", "altitude", "speed_kmh",
                    "bbox_x1", "bbox_y1", "bbox_x2", "bbox_y2"
                ])

    def log_detection(self, detection, depth=None, gps_data=None):
        record = {
            "timestamp": datetime.now().isoformat(),
            "session_id": self.session_id,
            "class_name": detection.get("class_name", "unknown"),
            "confidence": round(detection.get("confidence", 0), 4),
            "depth_cm": round(depth, 1) if depth is not None else None,
            "latitude": gps_data.get("latitude") if gps_data else None,
            "longitude": gps_data.get("longitude") if gps_data else None,
            "altitude": gps_data.get("altitude") if gps_data else None,
            "speed_kmh": gps_data.get("speed_kmh") if gps_data else None,
        }
        bbox = detection.get("bbox", [])
        record["bbox_x1"] = bbox[0] if len(bbox) > 0 else None
        record["bbox_y1"] = bbox[1] if len(bbox) > 1 else None
        record["bbox_x2"] = bbox[2] if len(bbox) > 2 else None
        record["bbox_y2"] = bbox[3] if len(bbox) > 3 else None
        self._records.append(record)

        if LOG_TO_CSV:
            self._write_csv(record)

    def _write_csv(self, record):
        try:
            with open(self.csv_path, "a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    record["timestamp"], record["session_id"], record["class_name"],
                    record["confidence"], record["depth_cm"],
                    record["latitude"], record["longitude"],
                    record["altitude"], record["speed_kmh"],
                    record["bbox_x1"], record["bbox_y1"],
                    record["bbox_x2"], record["bbox_y2"]
                ])
        except Exception:
            pass

    def get_records(self):
        return self._records

    def export_json(self, path=None):
        if path is None:
            path = os.path.join(os.path.dirname(self.csv_path), f"session_{self.session_id}.json")
        with open(path, "w") as f:
            json.dump(self._records, f, indent=2)
        return path

    def get_summary(self):
        counts = {}
        for r in self._records:
            cls = r["class_name"]
            counts[cls] = counts.get(cls, 0) + 1
        return {
            "session_id": self.session_id,
            "total_detections": len(self._records),
            "class_counts": counts
        }
