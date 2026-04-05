import tempfile

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from src.api.application.services.chat_service import ChatService
from src.api.application.services.ollama_service import OllamaService
from src.api.domain.schemas.chat import VoiceChatRequest

router = APIRouter(prefix="/voice", tags=["voice"])
chat_service = ChatService()
ollama_service = OllamaService()


@router.post("/chat")
async def voice_chat_to_text(
    file: UploadFile = File(...),
    model: str = Form("gemma3:4b"),
):
    temp_file_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
            temp_file.write(await file.read())
            temp_file_path = temp_file.name
        transcript = chat_service.transcribe(temp_file_path)
        result = ollama_service.generate(
            prompt=transcript,
            model=model,
        )

        return {
            "transcript": transcript,
            "model": result["model"],
            "response": result["response"],
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
        
        

@router.post("/voice_chat")
async def voice_chat(
    file: UploadFile = File(...), model: str = Form("gemma3:4b")
):
    return await chat_service.voice_chat(file, model)


@router.post("/voice_stream")
async def stream_voice_response(
    file: UploadFile = File(...), model: str = Form("gemma3:4b")
):
    return await chat_service.voice_chat(file, model)


@router.post("/text_stream")
async def stream_voice_response(
    file: UploadFile = File(...), model: str = Form("gemma3:4b")
):
    stream = chat_service.stream_text_chat(file,model)

    return StreamingResponse(
        stream,
        media_type="text/plain; charset=utf-8",
        headers={"Cache-Control": "no-cache"},
    )