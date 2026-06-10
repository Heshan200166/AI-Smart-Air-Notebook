import sounddevice as sd
import soundfile as sf
import os
from datetime import datetime


class VoiceRecorder:
    def __init__(self, sessions_dir="sessions", samplerate=16000, channels=1):
        self.sessions_dir = sessions_dir
        os.makedirs(self.sessions_dir, exist_ok=True)
        self.samplerate = samplerate
        self.channels = channels

    def record(self, duration: float, filename: str = None) -> str:
        if filename is None:
            filename = datetime.now().strftime("voice_%Y%m%d_%H%M%S.wav")
        path = os.path.join(self.sessions_dir, filename)
        data = sd.rec(int(duration * self.samplerate), samplerate=self.samplerate, channels=self.channels)
        sd.wait()
        sf.write(path, data, self.samplerate)
        return path
