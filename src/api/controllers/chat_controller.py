from fastapi import APIRouter, HTTPException

from src.api.application.services.ollama_service import OllamaService
from src.api.domain.schemas.chat import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["chat"])
ollama_service = OllamaService()


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    try:
        result = ollama_service.generate(
            prompt=request.prompt,
            model=request.model,
        )
        return ChatResponse(**result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
