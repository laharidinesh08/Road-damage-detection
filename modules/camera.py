import cv2
import time
from threading import Thread, Lock
from config import CAMERA_ID, CAPTURE_WIDTH, CAPTURE_HEIGHT, CAPTURE_FPS


class CameraStream:
    def __init__(self, src=CAMERA_ID):
        self.src = src
        self.cap = None
        self.frame = None
        self.grabbed = False
        self.stopped = False
        self.lock = Lock()
        self.fps = CAPTURE_FPS
        self._start_time = time.time()
        self._frame_count = 0

        if src is not None and src >= 0:
            self.cap = cv2.VideoCapture(src)
            if self.cap.isOpened():
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAPTURE_WIDTH)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAPTURE_HEIGHT)
                self.cap.set(cv2.CAP_PROP_FPS, CAPTURE_FPS)
                self.grabbed, self.frame = self.cap.read()

    def start(self):
        if self.cap and self.cap.isOpened():
            Thread(target=self._update, args=(), daemon=True).start()
        return self

    def _update(self):
        while not self.stopped:
            grabbed, frame = self.cap.read()
            with self.lock:
                self.grabbed = grabbed
                if grabbed:
                    self.frame = frame
                    self._frame_count += 1

    def read(self):
        with self.lock:
            return self.frame.copy() if self.frame is not None else None

    def stop(self):
        self.stopped = True
        if self.cap:
            self.cap.release()

    @property
    def is_opened(self):
        return self.cap is not None and self.cap.isOpened()

    def get_fps(self):
        elapsed = time.time() - self._start_time
        return self._frame_count / elapsed if elapsed > 0 else 0
