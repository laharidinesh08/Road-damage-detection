import cv2
import time
import sys
from config import SHOW_PREVIEW, WINDOW_NAME, DETECTION_INTERVAL
from modules.camera import CameraStream
from modules.model import RoadDamageDetector
from modules.ultrasonic import UltrasonicSensor
from modules.voice_alerts import VoiceAlertSystem
from modules.gps_tracker import GPSTracker
from modules.data_logger import DataLogger
from modules.cloud_upload import CloudUploader
from utils.preprocess import draw_detections, draw_info_panel


class RoadDamageDetectionSystem:
    def __init__(self):
        self.camera = None
        self.detector = RoadDamageDetector()
        self.ultrasonic = UltrasonicSensor()
        self.voice = VoiceAlertSystem()
        self.gps = GPSTracker()
        self.logger = DataLogger()
        self.cloud = CloudUploader()
        self.running = False
        self._last_detection_time = 0

    def start(self):
        print("[SYSTEM] Initializing Road Damage Detection System...")
        self.camera = CameraStream().start()

        if not self.camera.is_opened:
            print("[SYSTEM] No camera detected. Running in demo mode with synthetic frames.")
            self.demo_mode = True
        else:
            self.demo_mode = False

        self.running = True
        print("[SYSTEM] System started. Press 'q' to quit.")

        if SHOW_PREVIEW:
            cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)

        while self.running:
            if self.demo_mode:
                frame = self._generate_demo_frame()
            else:
                frame = self.camera.read()
            if frame is None:
                continue

            current_time = time.time()
            depth = self.ultrasonic.distance if self.ultrasonic else None
            gps_data = self.gps.get_data() if self.gps else None

            if current_time - self._last_detection_time >= DETECTION_INTERVAL:
                detections = self.detector.detect(frame)
                self._last_detection_time = current_time

                for det in detections:
                    self._handle_detection(det, depth, gps_data)

                frame = draw_detections(frame, detections)

            fps = self.camera.get_fps()
            frame = draw_info_panel(frame, fps, gps_data, depth)

            if SHOW_PREVIEW:
                cv2.imshow(WINDOW_NAME, frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    self.stop()
                    break

    def _handle_detection(self, detection, depth, gps_data):
        class_name = detection.get("class_name", "unknown")
        confidence = detection.get("confidence", 0)

        print(f"[DETECTED] {class_name} ({confidence:.2f})"
              f"{' | Depth: ' + f'{depth:.1f}cm' if depth else ''}"
              f"{' | GPS: ' + str(gps_data.get('position')) if gps_data and gps_data.get('has_fix') else ''}")

        self.voice.alert_by_class(class_name, depth)
        self.logger.log_detection(detection, depth, gps_data)
        self.cloud.queue_detection(detection)

    def _generate_demo_frame(self):
        import numpy as np
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        frame[:] = (50, 50, 50)
        t = time.time()
        cv2.ellipse(frame, (320, 300), (60, 20), 0, 0, 360, (30, 30, 30), -1)
        cv2.ellipse(frame, (320, 300), (50, 15), 0, 0, 360, (20, 20, 20), -1)
        for i in range(3):
            x = 100 + int(150 * (0.5 + 0.5 * np.sin(t * 0.5 + i * 2.1)))
            y = 240 + int(20 * np.sin(t * 1.3 + i * 1.7))
            cv2.rectangle(frame, (x - 10, y - 3), (x + 10, y + 3), (40, 40, 40), -1)
        cv2.putText(frame, "DEMO MODE - No Camera", (180, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 100, 100), 2)
        cv2.putText(frame, "Simulating road surface", (210, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (80, 80, 80), 1)
        time.sleep(0.03)
        return frame

    def stop(self):
        print("[SYSTEM] Shutting down...")
        self.running = False

        if self.camera:
            self.camera.stop()
        if self.ultrasonic:
            self.ultrasonic.stop()
        if self.voice:
            self.voice.stop()
        if self.gps:
            self.gps.stop()
        if self.cloud:
            self.cloud.stop()

        summary = self.logger.get_summary()
        print(f"[SUMMARY] Session: {summary['session_id']}")
        print(f"[SUMMARY] Total detections: {summary['total_detections']}")
        for cls, count in summary["class_counts"].items():
            print(f"  - {cls}: {count}")

        cv2.destroyAllWindows()
        print("[SYSTEM] Shutdown complete.")


def main():
    system = RoadDamageDetectionSystem()
    try:
        system.start()
    except KeyboardInterrupt:
        print("\n[SYSTEM] Interrupted by user.")
    finally:
        system.stop()


if __name__ == "__main__":
    main()
