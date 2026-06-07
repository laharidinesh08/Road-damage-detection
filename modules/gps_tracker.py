import time
import threading
from config import GPS_PORT, GPS_BAUD


class GPSTracker:
    def __init__(self, port=GPS_PORT, baud=GPS_BAUD):
        self.port = port
        self.baud = baud
        self.serial = None
        self.latitude = 0.0
        self.longitude = 0.0
        self.altitude = 0.0
        self.speed = 0.0
        self.fix_quality = 0
        self.running = False
        self._thread = None
        if port:
            self._connect()

    def _connect(self):
        try:
            import serial
            self.serial = serial.Serial(self.port, self.baud, timeout=1)
            time.sleep(2)
            self.running = True
            self._thread = threading.Thread(target=self._read_loop, daemon=True)
            self._thread.start()
        except Exception:
            self.serial = None

    def _read_loop(self):
        while self.running:
            try:
                if self.serial and self.serial.in_waiting:
                    line = self.serial.readline().decode("utf-8", errors="ignore").strip()
                    self._parse_nmea(line)
            except Exception:
                pass
            time.sleep(0.1)

    def _parse_nmea(self, sentence):
        if sentence.startswith("$GPGGA"):
            parts = sentence.split(",")
            if len(parts) >= 10 and parts[2] and parts[4]:
                try:
                    lat = self._parse_coord(parts[2], parts[3])
                    lon = self._parse_coord(parts[4], parts[5])
                    self.latitude = lat
                    self.longitude = lon
                    self.fix_quality = int(parts[6]) if parts[6] else 0
                    self.altitude = float(parts[9]) if parts[9] else 0.0
                except (ValueError, IndexError):
                    pass
        elif sentence.startswith("$GPRMC"):
            parts = sentence.split(",")
            if len(parts) >= 8:
                try:
                    self.speed = float(parts[7]) * 1.852 if parts[7] else 0.0
                except (ValueError, IndexError):
                    pass

    def _parse_coord(self, coord_str, direction):
        if not coord_str:
            return 0.0
        dot_idx = coord_str.find(".")
        if dot_idx < 4:
            return 0.0
        degrees = float(coord_str[:dot_idx - 2])
        minutes = float(coord_str[dot_idx - 2:])
        decimal = degrees + minutes / 60.0
        if direction in ("S", "W"):
            decimal = -decimal
        return decimal

    @property
    def has_fix(self):
        return self.fix_quality > 0

    @property
    def position(self):
        return (self.latitude, self.longitude)

    def get_data(self):
        return {
            "latitude": self.latitude,
            "longitude": self.longitude,
            "altitude": self.altitude,
            "speed_kmh": self.speed,
            "fix_quality": self.fix_quality,
            "has_fix": self.has_fix
        }

    def stop(self):
        self.running = False
        if self._thread:
            self._thread.join(timeout=1)
        if self.serial:
            self.serial.close()
