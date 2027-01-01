import base64
from datetime import datetime, timezone
from typing import Dict, List

import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import ApiAuditLog, ApiProviderConfig, User
from ..security import get_current_user

router = APIRouter(prefix="/api-management", tags=["api-management"])

PROVIDER_CATALOG: List[Dict[str, str]] = [
    {"id": "openai", "name": "OpenAI API", "category": "ai", "env": "OPENAI_API_KEY"},
    {"id": "gemini", "name": "Google Gemini API", "category": "ai", "env": "GEMINI_API_KEY"},
    {"id": "anthropic", "name": "Anthropic Claude API", "category": "ai", "env": "ANTHROPIC_API_KEY"},
    {"id": "groq", "name": "Groq High-Speed AI", "category": "ai", "env": "GROQ_API_KEY"},
    {"id": "ollama", "name": "Ollama Local LLM", "category": "ai", "env": "OLLAMA_BASE_URL"},
    {"id": "virustotal", "name": "VirusTotal API", "category": "cybersecurity", "env": "VIRUSTOTAL_API_KEY"},
    {"id": "safe_browsing", "name": "Google Safe Browsing", "category": "cybersecurity", "env": "SAFE_BROWSING_API_KEY"},
    {"id": "abuseipdb", "name": "AbuseIPDB API", "category": "network", "env": "ABUSEIPDB_API_KEY"},
    {"id": "urlhaus", "name": "URLhaus Threat Intel", "category": "cybersecurity", "env": "URLHAUS_AUTH_KEY"},
    {"id": "hibp", "name": "Have I Been Pwned API", "category": "cybersecurity", "env": "HIBP_API_KEY"},
    {"id": "ipinfo", "name": "IPinfo API", "category": "network", "env": "IPINFO_TOKEN"},
]


def _env_value(env_name: str) -> str:
    return getattr(settings, env_name, "") or ""


def _mask(key: str) -> str:
    if not key:
        return ""
    if len(key) <= 8:
        return "*" * len(key)
    return f"{key[:4]}{'*' * (len(key) - 8)}{key[-4:]}"


def _obfuscate(key: str) -> str:
    # Base64 encoding for DB rest storage (never returned to frontend)
    return base64.b64encode(key.encode("utf-8")).decode("utf-8")


def _ensure_catalog(db: Session) -> Dict[str, ApiProviderConfig]:
    existing = {r.provider_id: r for r in db.query(ApiProviderConfig).all()}
    changed = False
    for meta in PROVIDER_CATALOG:
        if meta["id"] not in existing:
            env_val = _env_value(meta["env"])
            row = ApiProviderConfig(
                provider_id=meta["id"],
                display_name=meta["name"],
                category=meta["category"],
                enabled=True,
                api_key_masked=_mask(env_val) if meta["id"] != "ollama" else env_val,
                last_status="configured" if env_val else "not_configured",
            )
            db.add(row)
            existing[meta["id"]] = row
            changed = True
    if changed:
        db.commit()
    return existing


class KeyUpdateRequest(BaseModel):
    api_key: str = Field(..., min_length=4, max_length=512)


@router.get("/providers")
def list_providers(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = _ensure_catalog(db)
    result = []
    for meta in PROVIDER_CATALOG:
        row = rows[meta["id"]]
        env_configured = bool(_env_value(meta["env"]))
        db_configured = bool(row.api_key_encrypted)
        configured = env_configured or db_configured
        result.append({
            "provider_id": row.provider_id,
            "display_name": row.display_name,
            "category": row.category,
            "env_var": meta["env"],
            "enabled": row.enabled,
            "configured": configured,
            "key_preview": row.api_key_masked if configured else "",
            "last_status": row.last_status if configured else "not_configured",
            "last_checked_at": row.last_checked_at.isoformat() if row.last_checked_at else None,
            "usage_count": row.usage_count,
            "error_count": row.error_count,
        })
    return {"providers": result}


@router.post("/providers/{provider_id}/toggle")
def toggle_provider(
    provider_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = _ensure_catalog(db)
    row = rows.get(provider_id)
    if not row:
        raise HTTPException(status_code=404, detail="Unknown provider.")
    row.enabled = not row.enabled
    db.add(
        ApiAuditLog(
            user_id=current_user.id,
            provider_id=provider_id,
            action="toggle",
            status="ok",
            message=f"Provider {'enabled' if row.enabled else 'disabled'} by user.",
        )
    )
    db.commit()
    return {"provider_id": provider_id, "enabled": row.enabled}


@router.put("/providers/{provider_id}/key")
def update_provider_key(
    provider_id: str,
    payload: KeyUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = _ensure_catalog(db)
    row = rows.get(provider_id)
    if not row:
        raise HTTPException(status_code=404, detail="Unknown provider.")
    clean = payload.api_key.strip()
    row.api_key_masked = _mask(clean)
    row.api_key_encrypted = _obfuscate(clean)
    row.last_status = "configured_untested"
    db.add(
        ApiAuditLog(
            user_id=current_user.id,
            provider_id=provider_id,
            action="update_key",
            status="ok",
            message="API key updated (masked preview only stored in logs).",
        )
    )
    db.commit()
    return {
        "provider_id": provider_id,
        "configured": True,
        "key_preview": row.api_key_masked,
        "last_status": row.last_status,
    }


@router.post("/providers/{provider_id}/test")
async def test_provider(
    provider_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = _ensure_catalog(db)
    row = rows.get(provider_id)
    if not row:
        raise HTTPException(status_code=404, detail="Unknown provider.")
    meta = next(m for m in PROVIDER_CATALOG if m["id"] == provider_id)
    env_val = _env_value(meta["env"])
    row.last_checked_at = datetime.now(timezone.utc)
    row.usage_count += 1

    if not row.enabled:
        row.last_status = "disabled"
        db.add(ApiAuditLog(user_id=current_user.id, provider_id=provider_id, action="test", status="disabled", message="Provider is disabled."))
        db.commit()
        return {"provider_id": provider_id, "status": "disabled", "message": "Provider is currently disabled."}

    if not env_val and not row.api_key_encrypted:
        row.last_status = "not_configured"
        db.add(ApiAuditLog(user_id=current_user.id, provider_id=provider_id, action="test", status="not_configured", message=f"{meta['env']} is not configured."))
        db.commit()
        return {
            "provider_id": provider_id,
            "status": "not_configured",
            "message": f"Missing credential ({meta['env']}). No fake success returned.",
        }

    # Lightweight real reachability check for Ollama
    if provider_id == "ollama":
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                r = await client.get(f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/tags")
                r.raise_for_status()
            row.last_status = "connected"
            msg = "Ollama local LLM server is reachable."
            status_val = "connected"
        except Exception as exc:
            row.last_status = "error"
            row.error_count += 1
            msg = f"Ollama server unreachable: {exc}"
            status_val = "error"
        db.add(ApiAuditLog(user_id=current_user.id, provider_id=provider_id, action="test", status=status_val, message=msg))
        db.commit()
        return {"provider_id": provider_id, "status": status_val, "message": msg}

    row.last_status = "configured_env" if env_val else "configured_db"
    msg = f"Credential present ({row.last_status}). Ready for live API requests."
    db.add(ApiAuditLog(user_id=current_user.id, provider_id=provider_id, action="test", status="ok", message=msg))
    db.commit()
    return {"provider_id": provider_id, "status": row.last_status, "message": msg}


@router.get("/audit-logs")
def get_audit_logs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logs = (
        db.query(ApiAuditLog)
        .filter(ApiAuditLog.user_id == current_user.id)
        .order_by(ApiAuditLog.created_at.desc())
        .limit(50)
        .all()
    )
    return {
        "logs": [
            {
                "id": l.id,
                "provider_id": l.provider_id,
                "action": l.action,
                "status": l.status,
                "message": l.message,
                "created_at": l.created_at.isoformat(),
            }
            for l in logs
        ]
    }
