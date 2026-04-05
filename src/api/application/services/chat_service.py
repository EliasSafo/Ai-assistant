import tempfile
from pathlib import Path

from fastapi.responses import StreamingResponse, FileResponse
from faster_whisper import WhisperModel
from typing import AsyncIterator
from src.api.application.services.ollama_service import OllamaService
from src.api.application.services.text_to_speech_service import TtsService
from src.api.application.utils.text_chunking import speakable_chunks
from src.api.domain.schemas.chat import VoiceChatRequest


class ChatService:
    def __init__(self) -> None:
        self.model = WhisperModel("base", device="cpu", compute_type="int8")
        self.ollama_service = OllamaService()
        self.tts_service = TtsService()

    def transcribe(self, file_path: str):
        segments, info = self.model.transcribe(file_path, beam_size=5)
        print(
            "Deetected language:",
            info.language,
            "probability:",
            info.language_probability,
        )

        full_text = []
        for segment in segments:
            print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
            full_text.append(segment.text)

        transcript = " ".join(full_text).strip()
        print("\nFinal transcript:")
        print(transcript)
        return " ".join(full_text).strip()

    async def stream_voice_chat(self, file, model) -> StreamingResponse:
        temp_file_path = await self._save_temp_file(file)
        try:
            transcript = self.transcribe(temp_file_path)

            def audio_generator():
                text_stream = self.ollama_service.generate_text_stream(
                    transcript, model
                )
                for chunk in speakable_chunks(text_stream):
                    yield from self.tts_service.synthesize_stream_raw(chunk)

            return StreamingResponse(
                audio_generator(),
                media_type="application/octet-stream",
            )
        finally:
            Path(temp_file_path).unlink(missing_ok=True)

    async def voice_chat(self, file, model) -> StreamingResponse:
        temp_file_path = await self._save_temp_file(file)
        try:
            transcript = self.transcribe(temp_file_path)
            ollama_result = self.ollama_service.generate(
                                transcript, model
                            )
            response_text = ollama_result["response"]
            wav_path = self.tts_service.synthesize_to_wav(response_text)
            return FileResponse(
                path=wav_path,
                media_type="audio/wav",
                filename="response.wav",
            )
        finally:
            Path(temp_file_path).unlink(missing_ok=True)


    async def stream_text_chat(self, file, model) -> AsyncIterator[bytes]:
        audio_path = await self._save_temp_file(file)
        transcript = self.transcribe(audio_path)
        for text_chunk in self.ollama_service.generate_text_stream(
            prompt=transcript,
            model=model,
        ):
            print(text_chunk.encode("utf-8"))
            yield text_chunk.encode("utf-8")

    async def _save_temp_file(self, file) -> str:
        suffix = Path(file.filename or "input.wav").suffix or ".wav"
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
            temp_file.write(await file.read())
            return temp_file.name
