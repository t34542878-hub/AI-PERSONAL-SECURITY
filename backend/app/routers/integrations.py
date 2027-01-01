from typing import Optional
from fastapi import APIRouter
from pydantic import BaseModel, Field

from ..services.external_providers import (
    ClaudeService,
    GeminiService,
    GroqService,
    OpenAIService,
    SafeBrowsingService,
    VirusTotalService,
)

router = APIRouter(prefix="/api", tags=["external-integrations"])


class PromptRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=8000)
    model: Optional[str] = None


class VirusTotalRequest(BaseModel):
    url: Optional[str] = None
    file_hash: Optional[str] = None


class SafeBrowsingRequest(BaseModel):
    url: str = Field(..., min_length=4, max_length=2000)


@router.get("/integrations/status")
def integrations_status():
    return {
        "providers": [
            GeminiService.status(),
            OpenAIService.status(),
            ClaudeService.status(),
            GroqService.status(),
            VirusTotalService.status(),
            SafeBrowsingService.status(),
        ]
    }


@router.post("/ai/gemini")
async def ai_gemini(payload: PromptRequest):
    return await GeminiService.generate(payload.prompt, payload.model or "gemini-2.5-flash")


@router.post("/ai/openai")
async def ai_openai(payload: PromptRequest):
    return await OpenAIService.generate(payload.prompt, payload.model or "gpt-4o-mini")


@router.post("/ai/claude")
async def ai_claude(payload: PromptRequest):
    return await ClaudeService.generate(payload.prompt, payload.model or "claude-3-5-sonnet-latest")


@router.post("/ai/groq")
async def ai_groq(payload: PromptRequest):
    return await GroqService.generate(payload.prompt, payload.model or "llama-3.3-70b-versatile")


@router.post("/security/virustotal")
async def security_virustotal(payload: VirusTotalRequest):
    return await VirusTotalService.scan(url=payload.url, file_hash=payload.file_hash)


@router.post("/security/safe-browsing")
async def security_safe_browsing(payload: SafeBrowsingRequest):
    return await SafeBrowsingService.check_url(payload.url)
