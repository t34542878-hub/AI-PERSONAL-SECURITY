from typing import Dict, List, Tuple
import httpx

from .config import settings

SUPPORTED_MODELS: List[Dict[str, str]] = [
    {"id": "gemini-2.5-flash", "provider": "gemini", "name": "Gemini 2.5 Flash"},
    {"id": "gemini-2.5-pro", "provider": "gemini", "name": "Gemini 2.5 Pro"},
    {"id": "gpt-4o-mini", "provider": "openai", "name": "GPT-4o Mini"},
    {"id": "claude-3-5-sonnet-latest", "provider": "anthropic", "name": "Claude 3.5 Sonnet"},
    {"id": "llama-3.3-70b-versatile", "provider": "groq", "name": "Groq Llama 3.3 70B"},
    {"id": "llama3.2", "provider": "ollama", "name": "Ollama Local (llama3.2)"},
]


def provider_status_map() -> Dict[str, bool]:
    return {
        "gemini": bool(settings.GEMINI_API_KEY),
        "openai": bool(settings.OPENAI_API_KEY),
        "anthropic": bool(settings.ANTHROPIC_API_KEY),
        "groq": bool(settings.GROQ_API_KEY),
        "ollama": bool(settings.OLLAMA_BASE_URL),
    }


def list_models_with_status() -> List[Dict]:
    statuses = provider_status_map()
    return [
        {**m, "configured": statuses.get(m["provider"], False)}
        for m in SUPPORTED_MODELS
    ]


def _get_provider(model_id: str) -> str:
    for m in SUPPORTED_MODELS:
        if m["id"] == model_id:
            return m["provider"]
    return "gemini"


async def _call_provider(
    provider: str, model_id: str, system_prompt: str, user_message: str
) -> Tuple[str, str]:
    if provider == "gemini":
        if not settings.GEMINI_API_KEY:
            return "", "not_configured"
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model_id}:generateContent?key={settings.GEMINI_API_KEY}"
        )
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_message}]}],
        }
        try:
            async with httpx.AsyncClient(timeout=25) as client:
                r = await client.post(url, json=payload)
                r.raise_for_status()
                return r.json()["candidates"][0]["content"]["parts"][0]["text"], "ok"
        except Exception as exc:
            return f"Gemini provider error: {exc}", "provider_error"

    if provider == "openai":
        if not settings.OPENAI_API_KEY:
            return "", "not_configured"
        try:
            async with httpx.AsyncClient(timeout=25) as client:
                r = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
                    json={
                        "model": model_id,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_message},
                        ],
                    },
                )
                r.raise_for_status()
                return r.json()["choices"][0]["message"]["content"], "ok"
        except Exception as exc:
            return f"OpenAI provider error: {exc}", "provider_error"

    if provider == "anthropic":
        if not settings.ANTHROPIC_API_KEY:
            return "", "not_configured"
        try:
            async with httpx.AsyncClient(timeout=25) as client:
                r = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": settings.ANTHROPIC_API_KEY,
                        "anthropic-version": "2023-06-01",
                    },
                    json={
                        "model": model_id,
                        "max_tokens": 1024,
                        "system": system_prompt,
                        "messages": [{"role": "user", "content": user_message}],
                    },
                )
                r.raise_for_status()
                return r.json()["content"][0]["text"], "ok"
        except Exception as exc:
            return f"Anthropic provider error: {exc}", "provider_error"

    if provider == "groq":
        if not settings.GROQ_API_KEY:
            return "", "not_configured"
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                r = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}"},
                    json={
                        "model": model_id,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_message},
                        ],
                    },
                )
                r.raise_for_status()
                return r.json()["choices"][0]["message"]["content"], "ok"
        except Exception as exc:
            return f"Groq provider error: {exc}", "provider_error"

    if provider == "ollama":
        base = settings.OLLAMA_BASE_URL.rstrip("/")
        if not base:
            return "", "not_configured"
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                r = await client.post(
                    f"{base}/api/chat",
                    json={
                        "model": model_id,
                        "stream": False,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_message},
                        ],
                    },
                )
                r.raise_for_status()
                return r.json()["message"]["content"], "ok"
        except Exception as exc:
            return f"Ollama local LLM unreachable: {exc}", "provider_error"

    return "", "not_configured"


async def generate_reply(
    model_id: str,
    user_message: str,
    language: str = "ta",
    memory_context: str = "",
) -> Tuple[str, str]:
    """
    Calls the requested AI provider, and if it is unconfigured, checks
    remaining configured cloud providers as automatic fallbacks.
    Never fabricates a successful AI response.
    """
    primary = _get_provider(model_id)
    system_prompt = (
        "You are AI Personal Security, a privacy-first personal AI guardian. "
        f"Preferred user language code: {language}. "
        "Respond clearly, accurately, and concisely."
    )
    if memory_context:
        system_prompt += f"\nApproved user context:\n{memory_context}"

    text, status = await _call_provider(primary, model_id, system_prompt, user_message)
    if status == "ok":
        return text, "ok"

    # Try configured cloud fallbacks automatically (excluding ollama unless explicitly requested)
    fallback_candidates = [
        ("gemini", "gemini-2.5-flash"),
        ("openai", "gpt-4o-mini"),
        ("anthropic", "claude-3-5-sonnet-latest"),
        ("groq", "llama-3.3-70b-versatile"),
    ]
    for fb_provider, fb_model in fallback_candidates:
        if fb_provider == primary:
            continue
        if provider_status_map().get(fb_provider):
            fb_text, fb_status = await _call_provider(
                fb_provider, fb_model, system_prompt, user_message
            )
            if fb_status == "ok":
                return fb_text, f"fallback:{fb_provider}"

    if status == "provider_error":
        return text, "provider_error"

    return (
        f"AI Provider ({primary}) is not configured yet. Configure GEMINI_API_KEY, "
        "OPENAI_API_KEY, ANTHROPIC_API_KEY, GROQ_API_KEY, or run Ollama locally "
        "to enable live AI Brain responses. No fake response was generated.",
        "not_configured",
    )
