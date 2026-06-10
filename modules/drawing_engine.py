import os
import cv2
import numpy as np
from datetime import datetime


class DrawingEngine:
    def __init__(self, sessions_dir="sessions"):
        self.sessions_dir = sessions_dir
        os.makedirs(self.sessions_dir, exist_ok=True)
        self.canvas_size = (720, 1280, 3)
        self.clear_canvas()

    def clear_canvas(self):
        self.canvas = np.zeros(self.canvas_size, dtype=np.uint8)
        self.canvas[:] = (255, 255, 255)

    def draw_line(self, p1, p2, color=(0, 0, 0), thickness=4):
        cv2.line(self.canvas, p1, p2, color, thickness)

    def save_canvas(self, name=None):
        if name is None:
            name = datetime.now().strftime("drawing_%Y%m%d_%H%M%S.png")
        path = os.path.join(self.sessions_dir, name)
        cv2.imwrite(path, self.canvas)
        return path
