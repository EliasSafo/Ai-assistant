import json

import requests

url = "http://localhost:11434/api/generate"

payload = {
    "model": "gemma3:4b",  # or llama3:8b (match ollama list)
    "prompt": "Write a diss track about a short programmer",
    "stream": True,
}

with requests.post(url, json=payload, stream=True) as response:
    if response.status_code != 200:
        print("Error:", response.text)
    else:
        for line in response.iter_lines():
            if line:
                data = json.loads(line.decode("utf-8"))
                print(data.get("response", ""), end="", flush=True)
