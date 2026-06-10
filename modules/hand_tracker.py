import cv2
import numpy as np
import threading
from pathlib import Path

# MediaPipe is optional at startup because some installs expose only the newer
# task-based API and omit the legacy `solutions` namespace.
try:
    import mediapipe as mp
except Exception:
    mp = None


class HandTracker:
    def __init__(self, max_hands=1, detection_conf=0.7, tracking_conf=0.5):
        # ensure attributes exist even if initialization fails (prevents destructor crashes)
        self.cap = None
        self._running = False
        self.callback = None
        self.backend = None
        self.available = False
        self.unavailable_reason = None
        self._video_timestamp_ms = 0
        self._model_path = Path(__file__).resolve().parent.parent / "assets" / "hand_landmarker.task"

        self.mp_hands = None
        self.hands = None
        self.mp_draw = None
        self.hand_landmarker = None
        self._hand_connections = None

        if mp is not None and hasattr(mp, "tasks") and self._model_path.exists():
            try:
                self._init_task_backend(max_hands, detection_conf, tracking_conf)
                return
            except Exception as exc:
                self.unavailable_reason = (
                    "MediaPipe Tasks hand landmarker could not initialize: "
                    f"{exc}"
                )

        if mp is not None and hasattr(mp, "solutions"):
            try:
                self._init_legacy_backend(max_hands, detection_conf, tracking_conf)
                return
            except Exception as exc:
                self.unavailable_reason = (
                    "MediaPipe legacy hand tracker could not initialize: "
                    f"{exc}"
                )

        if self.unavailable_reason is None:
            if mp is None:
                self.unavailable_reason = "MediaPipe is not installed in this Python environment."
            elif not self._model_path.exists() and not hasattr(mp, "solutions"):
                self.unavailable_reason = (
                    "This Python environment exposes the newer MediaPipe Tasks API only, "
                    "but assets/hand_landmarker.task is missing."
                )
            elif not self._model_path.exists():
                self.unavailable_reason = (
                    "The task-based MediaPipe hand model is missing at assets/hand_landmarker.task."
                )
            else:
                self.unavailable_reason = (
                    "This Python environment does not expose a usable MediaPipe hand-tracking API."
                )

    def _init_task_backend(self, max_hands, detection_conf, tracking_conf):
        self.mp_tasks = mp.tasks
        self.mp_vision = mp.tasks.vision
        base_options = self.mp_tasks.BaseOptions(model_asset_path=str(self._model_path))
        options = self.mp_vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=self.mp_vision.RunningMode.VIDEO,
            num_hands=max_hands,
            min_hand_detection_confidence=detection_conf,
            min_hand_presence_confidence=detection_conf,
            min_tracking_confidence=tracking_conf,
        )
        self.hand_landmarker = self.mp_vision.HandLandmarker.create_from_options(options)
        self.backend = "tasks"
        self.available = True
        self._hand_connections = self.mp_vision.HandLandmarksConnections.HAND_CONNECTIONS

    def _init_legacy_backend(self, max_hands, detection_conf, tracking_conf):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_conf,
            min_tracking_confidence=tracking_conf,
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.backend = "legacy"
        self.available = True
        self.unavailable_reason = None

    def start(self, camera_index=0, callback=None):
        if not self.available:
            return False
        if self._running:
            return True
        self.callback = callback
        self.cap = cv2.VideoCapture(camera_index)
        self._video_timestamp_ms = 0
        self._running = True
        t = threading.Thread(target=self._run, daemon=True)
        t.start()
        return True

    def _run(self):
        if not self.available or self.cap is None:
            return
        while self._running and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                break
            if self.backend == "tasks":
                self._run_tasks_frame(frame)
            else:
                self._run_legacy_frame(frame)
            cv2.imshow("Hand Tracker", frame)
            if cv2.waitKey(1) & 0xFF == 27:
                break
        self.stop()

    def _run_tasks_frame(self, frame):
        if self.hand_landmarker is None:
            return
        h, w = frame.shape[:2]
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        self._video_timestamp_ms += 33
        results = self.hand_landmarker.detect_for_video(mp_image, self._video_timestamp_ms)
        if not results.hand_landmarks:
            return
        for hand_landmarks in results.hand_landmarks:
            self._draw_landmarks(frame, hand_landmarks, self._hand_connections)
            lm_norm, lm_px = self._landmark_lists(hand_landmarks, w, h)
            if self.callback:
                try:
                    self.callback(lm_norm, lm_px)
                except Exception:
                    pass

    def _run_legacy_frame(self, frame):
        if self.hands is None:
            return
        h, w = frame.shape[:2]
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(frame_rgb)
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                lm_norm, lm_px = self._landmark_lists(hand_landmarks.landmark, w, h)
                if self.callback:
                    try:
                        self.callback(lm_norm, lm_px)
                    except Exception:
                        pass

    def _landmark_lists(self, landmarks, width, height):
        lm_norm = []
        lm_px = []
        for lm in landmarks:
            lm_norm.append((lm.x, lm.y))
            lm_px.append((int(lm.x * width), int(lm.y * height)))
        return lm_norm, lm_px

    def _draw_landmarks(self, frame, landmarks, connections):
        if not connections:
            return
        h, w = frame.shape[:2]
        points = [(int(lm.x * w), int(lm.y * h)) for lm in landmarks]
        for connection in connections:
            if hasattr(connection, "start") and hasattr(connection, "end"):
                start = connection.start
                end = connection.end
            else:
                start, end = connection
            cv2.line(frame, points[start], points[end], (0, 255, 0), 2)
        for point in points:
            cv2.circle(frame, point, 3, (0, 0, 255), -1)

    def stop(self):
        self._running = False
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()

    def __del__(self):
        self.stop()
