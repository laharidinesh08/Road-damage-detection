import cv2
import numpy as np


def resize_with_aspect_ratio(image, target_size=(416, 416)):
    h, w = image.shape[:2]
    scale = min(target_size[0] / w, target_size[1] / h)
    new_w, new_h = int(w * scale), int(h * scale)
    resized = cv2.resize(image, (new_w, new_h))
    canvas = np.zeros((target_size[1], target_size[0], 3), dtype=np.uint8)
    x_offset = (target_size[0] - new_w) // 2
    y_offset = (target_size[1] - new_h) // 2
    canvas[y_offset:y_offset + new_h, x_offset:x_offset + new_w] = resized
    return canvas


def normalize(image):
    return image.astype(np.float32) / 255.0


def apply_clahe(image):
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l = clahe.apply(l)
    enhanced = cv2.merge([l, a, b])
    return cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)


def remove_noise(image):
    return cv2.fastNlMeansDenoisingColored(image, None, 10, 10, 7, 21)


def preprocess_frame(frame, target_size=(416, 416)):
    processed = apply_clahe(frame)
    processed = remove_noise(processed)
    processed = resize_with_aspect_ratio(processed, target_size)
    processed = normalize(processed)
    return processed


def draw_detections(frame, detections):
    for det in detections:
        x1, y1, x2, y2 = det["bbox"]
        conf = det["confidence"]
        cls_name = det["class_name"]

        color = _get_class_color(cls_name)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        label = f"{cls_name} {conf:.2f}"
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
        cv2.rectangle(frame, (x1, y1 - th - 8), (x1 + tw + 8, y1), color, -1)
        cv2.putText(frame, label, (x1 + 4, y1 - 4),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    return frame


def _get_class_color(class_name):
    colors = {
        "pothole": (0, 0, 255),
        "crack": (0, 255, 255),
        "surface_wear": (0, 165, 255),
    }
    return colors.get(class_name, (0, 255, 0))


def draw_info_panel(frame, fps, gps_data=None, depth=None):
    cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    if gps_data and gps_data.get("has_fix"):
        lat = gps_data["latitude"]
        lon = gps_data["longitude"]
        cv2.putText(frame, f"GPS: {lat:.5f}, {lon:.5f}", (10, 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    if depth is not None:
        cv2.putText(frame, f"Depth: {depth:.1f} cm", (10, 75),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    return frame
