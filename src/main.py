from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.controllers.chat_controller import router as chat_router
from src.api.controllers.voice_chat_controller import router as voice_router

app = FastAPI(title="Local AI Assistant API")

origins = [
    "http://localhost:3000",  # React dev server
    "http://127.0.0.1:3000",
    # add your frontend URL later
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(voice_router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
