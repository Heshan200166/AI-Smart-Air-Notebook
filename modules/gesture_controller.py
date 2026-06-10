from typing import Dict


class GestureController:
    """Simple rule-based gesture controller using landmark positions.

    This is a lightweight placeholder. Replace or extend with ML models
    for production use.
    """

    def __init__(self):
        pass

    def detect_gesture(self, landmarks) -> str:
        # landmarks: list of (x,y) normalized coordinates
        if not landmarks:
            return "none"
        try:
            # Indices per MediaPipe: wrist=0, thumb_tip=4, index_tip=8, middle_tip=12, ring_tip=16, pinky_tip=20
            wrist = landmarks[0]
            index_tip = landmarks[8]
            index_pip = landmarks[6]
            middle_tip = landmarks[12]
            ring_tip = landmarks[16]
            pinky_tip = landmarks[20]

            # Draw if index finger is extended (tip above pip in image coordinates)
            if index_tip[1] < index_pip[1]:
                return "draw"

            # Fist detection: all finger tips close to wrist (folded)
            d_idx = ((index_tip[0] - wrist[0]) ** 2 + (index_tip[1] - wrist[1]) ** 2) ** 0.5
            d_mid = ((middle_tip[0] - wrist[0]) ** 2 + (middle_tip[1] - wrist[1]) ** 2) ** 0.5
            d_ring = ((ring_tip[0] - wrist[0]) ** 2 + (ring_tip[1] - wrist[1]) ** 2) ** 0.5
            d_pinky = ((pinky_tip[0] - wrist[0]) ** 2 + (pinky_tip[1] - wrist[1]) ** 2) ** 0.5
            avg_dist = (d_idx + d_mid + d_ring + d_pinky) / 4.0
            if avg_dist < 0.08:
                return "save"

            # Open palm (clear) could be detected by larger distances; leave for future
            return "idle"
        except Exception:
            return "none"
