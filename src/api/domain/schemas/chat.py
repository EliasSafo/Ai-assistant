from fastapi import File, Form, UploadFile
from pydantic import BaseModel, Field


class VoiceChatRequest(BaseModel):
    file: UploadFile = (File(...),)
    model: str = (Form(...),)


class ChatRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    model: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    model: str
    response: str
