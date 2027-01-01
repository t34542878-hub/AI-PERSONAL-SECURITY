from fastapi import APIRouter

from ..ai_providers import provider_status_map
from ..config import settings

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/health")
def health():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
    }


@router.get("/status")
def system_status():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database": "configured",
        "ai_providers": provider_status_map(),
        "threat_intelligence": {
            "virustotal": bool(settings.VIRUSTOTAL_API_KEY),
            "safe_browsing": bool(settings.SAFE_BROWSING_API_KEY),
        },
        "email_smtp": bool(settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASSWORD),
        "oauth_connectors": {
            "google": bool(settings.GOOGLE_CLIENT_ID and settings.GOOGLE_CLIENT_SECRET),
            "microsoft": bool(settings.MICROSOFT_CLIENT_ID and settings.MICROSOFT_CLIENT_SECRET),
            "dropbox": bool(settings.DROPBOX_CLIENT_ID and settings.DROPBOX_CLIENT_SECRET),
            "notion": bool(settings.NOTION_CLIENT_ID and settings.NOTION_CLIENT_SECRET),
            "slack": bool(settings.SLACK_CLIENT_ID and settings.SLACK_CLIENT_SECRET),
            "github": bool(settings.GITHUB_CLIENT_ID and settings.GITHUB_CLIENT_SECRET),
        },
    }
