import base64
from typing import Dict, Optional
import httpx

from ..config import settings


def _classify_http_error(status_code: int) -> str:
    if status_code in (401, 403):
        return "Authentication Failed"
    if status_code == 429:
        return "Rate Limited"
    return "Service Unavailable"


class GeminiService:
    provider_id = "gemini"
    env_var = "GEMINI_API_KEY"

    @classmethod
    def status(cls) -> Dict:
        if not settings.GEMINI_API_KEY:
            return {"provider": cls.provider_id, "name": "Google Gemini API", "env_var": cls.env_var, "status": "API Key Missing", "configured": False}
        return {"provider": cls.provider_id, "name": "Google Gemini API", "env_var": cls.env_var, "status": "Connected", "configured": True}

    @classmethod
    async def generate(cls, prompt: str, model: str = "gemini-2.5-flash") -> Dict:
        if not settings.GEMINI_API_KEY:
            return {"provider": cls.provider_id, "status": "API Key Missing", "reply": None, "error": "GEMINI_API_KEY is not configured."}
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={settings.GEMINI_API_KEY}"
        try:
            async with httpx.AsyncClient(timeout=25) as client:
                r = await client.post(url, json={"contents": [{"role": "user", "parts": [{"text": prompt}]}]})
                if r.status_code >= 400:
                    return {"provider": cls.provider_id, "status": _classify_http_error(r.status_code), "reply": None, "error": f"HTTP {r.status_code}"}
                text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                return {"provider": cls.provider_id, "status": "Connected", "reply": text, "error": None}
        except Exception as exc:
            return {"provider": cls.provider_id, "status": "Service Unavailable", "reply": None, "error": str(exc)}


class OpenAIService:
    provider_id = "openai"
    env_var = "OPENAI_API_KEY"

    @classmethod
    def status(cls) -> Dict:
        if not settings.OPENAI_API_KEY:
            return {"provider": cls.provider_id, "name": "OpenAI API", "env_var": cls.env_var, "status": "API Key Missing", "configured": False}
        return {"provider": cls.provider_id, "name": "OpenAI API", "env_var": cls.env_var, "status": "Connected", "configured": True}

    @classmethod
    async def generate(cls, prompt: str, model: str = "gpt-4o-mini") -> Dict:
        if not settings.OPENAI_API_KEY:
            return {"provider": cls.provider_id, "status": "API Key Missing", "reply": None, "error": "OPENAI_API_KEY is not configured."}
        try:
            async with httpx.AsyncClient(timeout=25) as client:
                r = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
                    json={"model": model, "messages": [{"role": "user", "content": prompt}]},
                )
                if r.status_code >= 400:
                    return {"provider": cls.provider_id, "status": _classify_http_error(r.status_code), "reply": None, "error": f"HTTP {r.status_code}"}
                text = r.json()["choices"][0]["message"]["content"]
                return {"provider": cls.provider_id, "status": "Connected", "reply": text, "error": None}
        except Exception as exc:
            return {"provider": cls.provider_id, "status": "Service Unavailable", "reply": None, "error": str(exc)}


class ClaudeService:
    provider_id = "claude"
    env_var = "ANTHROPIC_API_KEY"

    @classmethod
    def status(cls) -> Dict:
        if not settings.ANTHROPIC_API_KEY:
            return {"provider": cls.provider_id, "name": "Anthropic Claude API", "env_var": cls.env_var, "status": "API Key Missing", "configured": False}
        return {"provider": cls.provider_id, "name": "Anthropic Claude API", "env_var": cls.env_var, "status": "Connected", "configured": True}

    @classmethod
    async def generate(cls, prompt: str, model: str = "claude-3-5-sonnet-latest") -> Dict:
        if not settings.ANTHROPIC_API_KEY:
            return {"provider": cls.provider_id, "status": "API Key Missing", "reply": None, "error": "ANTHROPIC_API_KEY is not configured."}
        try:
            async with httpx.AsyncClient(timeout=25) as client:
                r = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={"x-api-key": settings.ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01"},
                    json={"model": model, "max_tokens": 1024, "messages": [{"role": "user", "content": prompt}]},
                )
                if r.status_code >= 400:
                    return {"provider": cls.provider_id, "status": _classify_http_error(r.status_code), "reply": None, "error": f"HTTP {r.status_code}"}
                text = r.json()["content"][0]["text"]
                return {"provider": cls.provider_id, "status": "Connected", "reply": text, "error": None}
        except Exception as exc:
            return {"provider": cls.provider_id, "status": "Service Unavailable", "reply": None, "error": str(exc)}


class VirusTotalService:
    provider_id = "virustotal"
    env_var = "VIRUSTOTAL_API_KEY"

    @classmethod
    def status(cls) -> Dict:
        if not settings.VIRUSTOTAL_API_KEY:
            return {"provider": cls.provider_id, "name": "VirusTotal API", "env_var": cls.env_var, "status": "API Key Missing", "configured": False}
        return {"provider": cls.provider_id, "name": "VirusTotal API", "env_var": cls.env_var, "status": "Connected", "configured": True}

    @classmethod
    async def scan(cls, url: Optional[str] = None, file_hash: Optional[str] = None) -> Dict:
        if not settings.VIRUSTOTAL_API_KEY:
            return {"provider": cls.provider_id, "status": "API Key Missing", "conclusive": False, "result": None, "error": "VIRUSTOTAL_API_KEY is not configured."}
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                if file_hash:
                    endpoint = f"https://www.virustotal.com/api/v3/files/{file_hash.strip()}"
                elif url:
                    url_id = base64.urlsafe_b64encode(url.strip().encode("utf-8")).decode("utf-8").strip("=")
                    endpoint = f"https://www.virustotal.com/api/v3/urls/{url_id}"
                else:
                    return {"provider": cls.provider_id, "status": "Invalid Input", "conclusive": False, "result": None, "error": "Provide url or file_hash."}
                r = await client.get(endpoint, headers={"x-apikey": settings.VIRUSTOTAL_API_KEY})
                if r.status_code == 404:
                    return {"provider": cls.provider_id, "status": "Connected", "conclusive": False, "result": None, "error": "Not previously indexed in VirusTotal."}
                if r.status_code >= 400:
                    return {"provider": cls.provider_id, "status": _classify_http_error(r.status_code), "conclusive": False, "result": None, "error": f"HTTP {r.status_code}"}
                stats = r.json()["data"]["attributes"]["last_analysis_stats"]
                return {"provider": cls.provider_id, "status": "Connected", "conclusive": True, "result": stats, "error": None}
        except Exception as exc:
            return {"provider": cls.provider_id, "status": "Service Unavailable", "conclusive": False, "result": None, "error": str(exc)}


class SafeBrowsingService:
    provider_id = "safe_browsing"
    env_var = "GOOGLE_SAFE_BROWSING_API_KEY"

    @classmethod
    def status(cls) -> Dict:
        if not settings.SAFE_BROWSING_API_KEY:
            return {"provider": cls.provider_id, "name": "Google Safe Browsing API", "env_var": cls.env_var, "status": "API Key Missing", "configured": False}
        return {"provider": cls.provider_id, "name": "Google Safe Browsing API", "env_var": cls.env_var, "status": "Connected", "configured": True}

    @classmethod
    async def check_url(cls, url: str) -> Dict:
        if not settings.SAFE_BROWSING_API_KEY:
            return {"provider": cls.provider_id, "status": "API Key Missing", "conclusive": False, "matches": None, "error": "GOOGLE_SAFE_BROWSING_API_KEY is not configured."}
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                r = await client.post(
                    f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={settings.SAFE_BROWSING_API_KEY}",
                    json={
                        "client": {"clientId": "ai-personal-security", "clientVersion": "2.0.0"},
                        "threatInfo": {
                            "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE"],
                            "platformTypes": ["ANY_PLATFORM"],
                            "threatEntryTypes": ["URL"],
                            "threatEntries": [{"url": url.strip()}],
                        },
                    },
                )
                if r.status_code >= 400:
                    return {"provider": cls.provider_id, "status": _classify_http_error(r.status_code), "conclusive": False, "matches": None, "error": f"HTTP {r.status_code}"}
                matches = r.json().get("matches", [])
                return {"provider": cls.provider_id, "status": "Connected", "conclusive": True, "matches": matches, "error": None}
        except Exception as exc:
            return {"provider": cls.provider_id, "status": "Service Unavailable", "conclusive": False, "matches": None, "error": str(exc)}


class GroqService:
    provider_id = "groq"
    env_var = "GROQ_API_KEY"
    endpoint = "https://api.groq.com/openai/v1/chat/completions"

    @classmethod
    def _is_configured(cls) -> bool:
        return bool((settings.GROQ_API_KEY or "").strip())

    @classmethod
    def status(cls) -> Dict:
        if not cls._is_configured():
            return {
                "provider": cls.provider_id,
                "name": "Groq API",
                "env_var": cls.env_var,
                "status": "Not configured",
                "configured": False,
            }
        return {
            "provider": cls.provider_id,
            "name": "Groq API",
            "env_var": cls.env_var,
            "status": "Configured",
            "configured": True,
        }

    @classmethod
    async def generate(
        cls,
        prompt: str,
        model: str = "llama-3.3-70b-versatile",
        max_retries: int = 2,
    ) -> Dict:
        key = (settings.GROQ_API_KEY or "").strip()
        if not key:
            return {
                "provider": cls.provider_id,
                "status": "Not configured",
                "reply": None,
                "error": "GROQ_API_KEY is not configured.",
            }

        last_error = "Connection failed"
        for attempt in range(max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=20.0) as client:
                    r = await client.post(
                        cls.endpoint,
                        headers={"Authorization": f"Bearer {key}"},
                        json={
                            "model": model,
                            "messages": [{"role": "user", "content": prompt}],
                        },
                    )
                if r.status_code == 200:
                    text = r.json()["choices"][0]["message"]["content"]
                    return {
                        "provider": cls.provider_id,
                        "status": "Connected",
                        "reply": text,
                        "error": None,
                    }
                if r.status_code in (401, 403):
                    return {
                        "provider": cls.provider_id,
                        "status": "Connection failed",
                        "reply": None,
                        "error": f"Authentication failed (HTTP {r.status_code}).",
                    }
                if r.status_code == 429 or r.status_code >= 500:
                    last_error = f"HTTP {r.status_code}"
                    if attempt < max_retries:
                        continue
                    return {
                        "provider": cls.provider_id,
                        "status": "Connection failed",
                        "reply": None,
                        "error": last_error,
                    }
                return {
                    "provider": cls.provider_id,
                    "status": "Connection failed",
                    "reply": None,
                    "error": f"HTTP {r.status_code}",
                }
            except httpx.TimeoutException:
                last_error = "Request timed out."
                if attempt < max_retries:
                    continue
            except Exception as exc:
                last_error = str(exc)
                if attempt < max_retries:
                    continue

        return {
            "provider": cls.provider_id,
            "status": "Connection failed",
            "reply": None,
            "error": last_error,
        }

