import serial
import time
from threading import Thread, Lock
from config import ARDUINO_PORT, ARDUINO_BAUD, ULTRASONIC_ALERT_DISTANCE


class UltrasonicSensor:
    def __init__(self, port=ARDUINO_PORT, baud=ARDUINO_BAUD):
        self.port = port
        self.baud = baud
        self.serial = None
        self._distance = 0.0
        self.lock = Lock()
        self.running = False
        self._thread = None
        if port:
            self._connect()

    def _connect(self):
        try:
            self.serial = serial.Serial(self.port, self.baud, timeout=1)
            time.sleep(2)
            self.running = True
            self._thread = Thread(target=self._read_loop, daemon=True)
            self._thread.start()
        except (serial.SerialException, FileNotFoundError):
            self.serial = None

    def _read_loop(self):
        while self.running:
            try:
                if self.serial and self.serial.in_waiting:
                    line = self.serial.readline().decode("utf-8").strip()
                    if line and self._is_float(line):
                        with self.lock:
                            self._distance = float(line)
            except Exception:
                pass
            time.sleep(0.05)

    def _is_float(self, s):
        try:
            float(s)
            return True
        except ValueError:
            return False

    @property
    def distance(self):
        with self.lock:
            return self._distance

    @property
    def is_pothole(self):
        return 0 < self.distance < ULTRASONIC_ALERT_DISTANCE

    def stop(self):
        self.running = False
        if self._thread:
            self._thread.join(timeout=1)
        if self.serial:
            self.serial.close()

    def get_data(self):
        return {
            "distance_cm": self.distance,
            "is_pothole": self.is_pothole,
            "alert_distance_cm": ULTRASONIC_ALERT_DISTANCE
        }
