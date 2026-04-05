import re
from typing import Iterator


def speakable_chunks(token_stream: Iterator[str]) -> Iterator[str]:
    buffer = ""

    for token in token_stream:
        buffer += token

        if re.search(r"[.!?]\s*$", buffer) or len(buffer) > 140:
            chunk = buffer.strip()
            if chunk:
                yield chunk
            buffer = ""

        if buffer.strip():
            yield buffer.strip()
