from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from anthropic import AsyncAnthropic
from openai import AsyncOpenAI


class VoiceParser:
    def __init__(self, openai_api_key: str, anthropic_api_key: str, prompt_path: Path) -> None:
        self.openai = AsyncOpenAI(api_key=openai_api_key) if openai_api_key else None
        self.anthropic = AsyncAnthropic(api_key=anthropic_api_key) if anthropic_api_key else None
        self.prompt_path = prompt_path

    async def transcribe(self, audio_path: Path) -> str:
        if self.openai is None:
            raise RuntimeError("OPENAI_API_KEY is not configured")
        with audio_path.open("rb") as audio:
            result = await self.openai.audio.transcriptions.create(
                model="whisper-1",
                file=audio,
                language="ru",
            )
        return result.text

    async def parse_transcript(self, transcript: str) -> dict[str, Any]:
        if self.anthropic is None:
            raise RuntimeError("ANTHROPIC_API_KEY is not configured")
        prompt = self.prompt_path.read_text(encoding="utf-8")
        response = await self.anthropic.messages.create(
            model="claude-3-5-sonnet-latest",
            max_tokens=800,
            temperature=0,
            system=prompt,
            messages=[{"role": "user", "content": transcript}],
        )
        text = "".join(block.text for block in response.content if block.type == "text")
        return json.loads(text)

