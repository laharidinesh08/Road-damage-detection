import cv2
import numpy as np
from config import CONFIDENCE_THRESHOLD, NMS_THRESHOLD, CLASS_NAMES, INPUT_SIZE, MODEL_TYPE


class RoadDamageDetector:
    def __init__(self, model_path=None):
        self.model = None
        self.model_type = MODEL_TYPE
        self.input_size = INPUT_SIZE
        self.class_names = CLASS_NAMES
        self._load_model(model_path)

    def _load_model(self, model_path):
        if self.model_type == "yolo":
            try:
                from ultralytics import YOLO
                self.model = YOLO(model_path or "yolov8n.pt")
                self.model_type = "yolo"
            except ImportError:
                self.model = None
        else:
            try:
                from tensorflow.keras.models import load_model
                if model_path:
                    self.model = load_model(model_path)
                else:
                    self.model = self._build_cnn_model()
            except ImportError:
                self.model = None

    def _build_cnn_model(self):
        try:
            from tensorflow.keras import layers, models
            model = models.Sequential([
                layers.Conv2D(32, (3, 3), activation='relu', input_shape=(*self.input_size, 3)),
                layers.MaxPooling2D(2, 2),
                layers.Conv2D(64, (3, 3), activation='relu'),
                layers.MaxPooling2D(2, 2),
                layers.Conv2D(128, (3, 3), activation='relu'),
                layers.MaxPooling2D(2, 2),
                layers.Flatten(),
                layers.Dense(256, activation='relu'),
                layers.Dropout(0.5),
                layers.Dense(len(self.class_names), activation='softmax')
            ])
            model.compile(optimizer='adam',
                          loss='sparse_categorical_crossentropy',
                          metrics=['accuracy'])
            return model
        except ImportError:
            return None

    def detect(self, frame):
        if frame is None:
            return []

        if self.model is None:
            return self._rule_based_detection(frame)

        if self.model_type == "yolo":
            return self._yolo_detect(frame)
        else:
            return self._cnn_detect(frame)

    def _yolo_detect(self, frame):
        results = self.model(frame, conf=CONFIDENCE_THRESHOLD, iou=NMS_THRESHOLD, verbose=False)
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue
            for i in range(len(boxes)):
                x1, y1, x2, y2 = boxes.xyxy[i].tolist()
                conf = boxes.conf[i].item()
                cls_id = int(boxes.cls[i].item())
                cls_name = self.class_names[cls_id] if cls_id < len(self.class_names) else f"class_{cls_id}"
                detections.append({
                    "bbox": [int(x1), int(y1), int(x2), int(y2)],
                    "confidence": conf,
                    "class_name": cls_name,
                    "class_id": cls_id
                })
        return detections

    def _cnn_detect(self, frame):
        h, w = frame.shape[:2]
        resized = cv2.resize(frame, self.input_size)
        normalized = resized / 255.0
        input_batch = np.expand_dims(normalized, axis=0)

        preds = self.model.predict(input_batch, verbose=0)[0]
        max_idx = np.argmax(preds)
        confidence = preds[max_idx]

        if confidence >= CONFIDENCE_THRESHOLD:
            return [{
                "bbox": [0, 0, w, h],
                "confidence": float(confidence),
                "class_name": self.class_names[max_idx],
                "class_id": max_idx
            }]
        return []

    def _rule_based_detection(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blur, 50, 150)
        edge_density = np.sum(edges > 0) / edges.size

        detections = []
        if edge_density > 0.08:
            detections.append({
                "bbox": [0, 0, frame.shape[1], frame.shape[0]],
                "confidence": min(edge_density * 3, 0.95),
                "class_name": "crack",
                "class_id": 0
            })
        return detections

    def train(self, images, labels, epochs=10):
        if self.model is None or self.model_type == "yolo":
            return
        images = np.array([cv2.resize(img, self.input_size) / 255.0 for img in images])
        labels = np.array(labels)
        self.model.fit(images, labels, epochs=epochs, validation_split=0.2)
        return self.model

    def save(self, path):
        if self.model is not None:
            if self.model_type == "yolo":
                self.model.export(format="onnx")
            else:
                self.model.save(path)
