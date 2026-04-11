import json
from typing import Iterator

import requests

OLLAMA_URL = "http://localhost:11434/api/generate"

SYSTEM_PROMPT = "You are a personal assistant designed to answer questions. Keep your answers short unless explicitly asked to do so. Everything after thisis the user request"

class OllamaService:

    def __init__(self) -> None:
        self.system_prompt = SYSTEM_PROMPT

    def generate(self, prompt: str, model: str) -> dict:
        prompt = self.system_prompt + prompt 
        payload = {"model": model, "prompt": prompt, "stream": False}
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        response.raise_for_status()
        data = response.json()
        return {
            "model": data["model"],
            "response": data["response"],
        }

    def generate_text_stream(self, prompt: str, model: str) -> Iterator[str]:
        prompt = self.system_prompt + prompt 
        with requests.post(
            OLLAMA_URL,
            json={"model": model, "prompt": prompt, "stream": True},
            stream=True,
            timeout=120,
        ) as response:
            response.raise_for_status()

            for line in response.iter_lines(decode_unicode=True):
                if not line:
                    continue
                chunk = json.loads(line)
                text = chunk.get("response", "")
                if text:
                    yield text
