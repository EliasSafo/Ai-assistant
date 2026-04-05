from pathlib import Path
from typing import Iterator
import tempfile
import wave
from piper import PiperVoice


class TtsService:
    def __init__(self) -> None:
        model_path = Path("en_GB-northern_english_male-medium.onnx")
        self.voice = PiperVoice.load(str(model_path))

    def synthesize_stream_raw(self, text: str) -> Iterator[bytes]:
        for chunk in self.voice.synthesize(text):
            yield chunk.audio_int16_bytes

    def synthesize_to_wav(self, text:str) -> str:
        text = f"you stupid cunt, {text} NOW FUCKING LEAVE ME ALONE!"
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
            output_path = temp_file.name
        with wave.open(output_path,"wb") as wav_file:
            self.voice.synthesize_wav(text, wav_file)
        return output_path
