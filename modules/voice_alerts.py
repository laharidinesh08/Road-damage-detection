import threading
import time
from config import ALERT_VOLUME, ALERT_RATE


class VoiceAlertSystem:
    def __init__(self):
        self._engine = None
        self._lock = threading.Lock()
        self._last_alert_time = {}
        self._alert_cooldown = 3.0
        self._init_engine()

    def _init_engine(self):
        try:
            import pyttsx3
            self._engine = pyttsx3.init()
            self._engine.setProperty("volume", ALERT_VOLUME)
            self._engine.setProperty("rate", ALERT_RATE)
        except ImportError:
            try:
                import win32com.client
                self._engine = win32com.client.Dispatch("SAPI.SpVoice")
            except ImportError:
                self._engine = None

    def speak(self, message, blocking=False):
        if self._engine is None:
            return

        now = time.time()
        if message in self._last_alert_time:
            if now - self._last_alert_time[message] < self._alert_cooldown:
                return
        self._last_alert_time[message] = now

        def _say():
            with self._lock:
                try:
                    if hasattr(self._engine, "say"):
                        self._engine.say(message)
                        if blocking:
                            self._engine.runAndWait()
                    else:
                        self._engine.Speak(message)
                except Exception:
                    pass

        if blocking:
            _say()
        else:
            threading.Thread(target=_say, daemon=True).start()

    def alert_pothole(self, distance=None):
        msg = "Pothole ahead" if distance is None else f"Pothole ahead, depth {distance:.0f} centimeters"
        self.speak(msg)

    def alert_crack(self):
        self.speak("Crack detected on road surface")

    def alert_surface_wear(self):
        self.speak("Rough road surface ahead")

    def alert_by_class(self, class_name, depth=None):
        if class_name == "pothole":
            self.alert_pothole(depth)
        elif class_name == "crack":
            self.alert_crack()
        elif class_name == "surface_wear":
            self.alert_surface_wear()

    def stop(self):
        if self._engine and hasattr(self._engine, "stop"):
            try:
                self._engine.stop()
            except Exception:
                pass
