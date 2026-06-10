import whisper


class SpeechToText:
    def __init__(self, model_size="small", device="cpu"):
        # Load Whisper model (local)
        self.model = whisper.load_model(model_size, device=device)

    def transcribe(self, audio_path: str) -> str:
        result = self.model.transcribe(audio_path)
        return result.get("text", "")
