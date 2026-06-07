import os

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")
DATA_DIR = os.path.join(BASE_DIR, "data")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# Camera
CAMERA_ID = -1  # -1 for demo mode; set to 0 for laptop camera
CAPTURE_WIDTH = 640
CAPTURE_HEIGHT = 480
CAPTURE_FPS = 30

# Detection
CONFIDENCE_THRESHOLD = 0.5
NMS_THRESHOLD = 0.4
DETECTION_INTERVAL = 0.5  # seconds between detections

# Deep Learning Model
MODEL_PATH = os.path.join(MODEL_DIR, "road_damage_model.h5")
MODEL_TYPE = "yolo"  # "yolo" or "cnn"
YOLO_MODEL_PATH = os.path.join(MODEL_DIR, "yolov8n.pt")
CLASS_NAMES = ["crack", "pothole", "surface_wear"]
INPUT_SIZE = (416, 416)

# Arduino / Ultrasonic
ARDUINO_PORT = None  # Set to "COM3" when Arduino is connected
ARDUINO_BAUD = 9600
ULTRASONIC_ALERT_DISTANCE = 15  # cm

# GPS
GPS_PORT = None  # Set to "COM4" when GPS is connected
GPS_BAUD = 9600

# Voice Alerts
ALERT_VOLUME = 0.8
ALERT_RATE = 150  # words per minute

# Cloud
CLOUD_UPLOAD_ENABLED = False
CLOUD_API_URL = "https://api.example.com/road-data"
CLOUD_API_KEY = ""

# Logging
LOG_TO_CSV = True
CSV_LOG_PATH = os.path.join(DATA_DIR, "road_damage_log.csv")

# Display
SHOW_PREVIEW = False  # Set to True if a display (monitor) is available
WINDOW_NAME = "Road Damage Detection"
