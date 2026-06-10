# AI Smart Air Notebook

Touchless note-taking and mathematical assistant using computer vision, speech recognition, and AI.

This repository contains a scaffold for the AI Smart Air Notebook project. It is built to be fully offline, modular, and Python-based (target: Python 3.11).

Quick start

1. Use the bundled Python 3.11 virtual environment and activate it.

```bash
# Windows PowerShell
.\.venv311\Scripts\Activate.ps1
```

2. Install dependencies (ffmpeg must be installed system-wide for Whisper and audio handling).

```bash
pip install -r requirements.txt
```

3. Run the application:

```bash
python main.py
```

Project layout

- `main.py` - PyQt6 application entry and UI skeleton.
- `modules/` - Reusable modules: hand tracking, gesture controller, drawing engine, voice recorder, speech-to-text, OCR, equation solver, and database helpers.
- `sessions/` - Saved session assets (created at runtime).
- `assets/hand_landmarker.task` - MediaPipe task model used by the hand tracker.
- `database/` - SQLite database (created at runtime).
- `assets/` - Static assets (icons, images).
- `exports/` - Exported notes and data.

Next steps

- Implement UI canvas integration with `modules/drawing_engine.py`.
- Wire `modules/hand_tracker.py` landmarks to `modules/gesture_controller.py`.
- Add unit tests and CI.
# Ai-Smart-Air-Notebook