from PyQt6 import QtWidgets, QtGui, QtCore
import sys
import cv2
import numpy as np

from modules.hand_tracker import HandTracker
from modules.drawing_engine import DrawingEngine
from modules.gesture_controller import GestureController


class DrawingCanvas(QtWidgets.QLabel):
    def __init__(self, drawing_engine: DrawingEngine, parent=None):
        super().__init__(parent)
        self.drawing_engine = drawing_engine
        self.setMinimumSize(640, 480)

    def refresh(self):
        canvas = self.drawing_engine.canvas.copy()
        # convert BGR (cv2) to RGB
        canvas_rgb = cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)
        h, w, ch = canvas_rgb.shape
        bytes_per_line = ch * w
        image = QtGui.QImage(canvas_rgb.data, w, h, bytes_per_line, QtGui.QImage.Format.Format_RGB888)
        pix = QtGui.QPixmap.fromImage(image).scaled(self.size(), QtCore.Qt.AspectRatioMode.KeepAspectRatio)
        self.setPixmap(pix)


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI Smart Air Notebook")
        self.resize(1200, 800)
        self._build_ui()

        # components
        self.hand_tracker = HandTracker()
        self.drawing_engine = DrawingEngine(sessions_dir="sessions")
        self.gesture = GestureController()

        self._last_point = None
        self._drawing_enabled = False

        if not self.hand_tracker.available:
            message = self.hand_tracker.unavailable_reason or (
                "This Python environment could not initialize MediaPipe hand tracking."
            )
            self.statusBar().showMessage(
                message,
                10000,
            )

    def _build_ui(self):
        # Central widget and layout
        central = QtWidgets.QWidget()
        layout = QtWidgets.QHBoxLayout(central)

        # Left sidebar
        self.sidebar = QtWidgets.QListWidget()
        self.sidebar.addItems(["Notebook", "Sessions", "Settings"]) 
        self.sidebar.setFixedWidth(200)

        # Main area (canvas)
        self.canvas_widget = DrawingCanvas(DrawingEngine())

        # Right session panel (placeholder)
        self.session_panel = QtWidgets.QListWidget()
        self.session_panel.setFixedWidth(240)

        layout.addWidget(self.sidebar)
        layout.addWidget(self.canvas_widget, 1)
        layout.addWidget(self.session_panel)

        self.setCentralWidget(central)

        # Toolbar
        toolbar = QtWidgets.QToolBar("Main")
        toolbar.setIconSize(QtCore.QSize(24, 24))
        self.addToolBar(toolbar)

        start_cam_action = QtGui.QAction("Start Camera", self)
        start_cam_action.triggered.connect(self._start_camera)
        toolbar.addAction(start_cam_action)

        save_action = QtGui.QAction("Save Drawing", self)
        save_action.triggered.connect(self._save_drawing)
        toolbar.addAction(save_action)

        clear_action = QtGui.QAction("Clear", self)
        clear_action.triggered.connect(self._clear_canvas)
        toolbar.addAction(clear_action)

        # Timer to refresh canvas
        self._timer = QtCore.QTimer(self)
        self._timer.setInterval(100)
        self._timer.timeout.connect(self.canvas_widget.refresh)
        self._timer.start()

    def _start_camera(self):
        # start hand tracker and pass callback
        if not self.hand_tracker.available:
            message = self.hand_tracker.unavailable_reason or (
                "This Python environment could not initialize MediaPipe hand tracking.\n\n"
                "Activate the Python 3.11 virtual environment in .venv311 or make sure assets/hand_landmarker.task exists."
            )
            QtWidgets.QMessageBox.information(
                self,
                "Hand Tracking Unavailable",
                message,
            )
            return
        self.hand_tracker.start(callback=self._on_landmarks)

    def _on_landmarks(self, lm_norm, lm_px):
        # called from hand tracker thread
        gesture = self.gesture.detect_gesture(lm_norm)
        if gesture == "draw":
            # index tip normalized
            x_norm, y_norm = lm_norm[8]
            h, w = self.canvas_widget.drawing_engine.canvas.shape[:2]
            x = int(x_norm * w)
            y = int(y_norm * h)
            if self._last_point is None:
                self._last_point = (x, y)
            else:
                self.canvas_widget.drawing_engine.draw_line(self._last_point, (x, y), color=(0, 0, 0), thickness=4)
                self._last_point = (x, y)
        elif gesture == "save":
            # save current canvas
            path = self.canvas_widget.drawing_engine.save_canvas()
            print("Saved drawing:", path)
            self._last_point = None
        else:
            # idle / not drawing
            self._last_point = None

    def _save_drawing(self):
        path = self.canvas_widget.drawing_engine.save_canvas()
        QtWidgets.QMessageBox.information(self, "Saved", f"Saved drawing to: {path}")

    def _clear_canvas(self):
        self.canvas_widget.drawing_engine.clear_canvas()


def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setStyle("Fusion")
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
