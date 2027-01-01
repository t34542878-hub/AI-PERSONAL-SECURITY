from fastapi import APIRouter

from ..config import settings

router = APIRouter(prefix="/connectors", tags=["connectors"])


@router.get("")
def list_connectors():
    google_ok = bool(settings.GOOGLE_CLIENT_ID and settings.GOOGLE_CLIENT_SECRET)
    ms_ok = bool(settings.MICROSOFT_CLIENT_ID and settings.MICROSOFT_CLIENT_SECRET)
    return {
        "connectors": [
            {
                "id": "google_drive",
                "name": "Google Drive",
                "category": "Storage",
                "configured": google_ok,
                "status": "ready_to_connect" if google_ok else "not_configured",
                "required_env": ["GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"],
                "permissions": ["drive.readonly"],
            },
            {
                "id": "gmail",
                "name": "Gmail",
                "category": "Email",
                "configured": google_ok,
                "status": "ready_to_connect" if google_ok else "not_configured",
                "required_env": ["GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"],
                "permissions": ["gmail.readonly"],
            },
            {
                "id": "google_calendar",
                "name": "Google Calendar",
                "category": "Productivity",
                "configured": google_ok,
                "status": "ready_to_connect" if google_ok else "not_configured",
                "required_env": ["GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"],
                "permissions": ["calendar.readonly"],
            },
            {
                "id": "microsoft_outlook",
                "name": "Microsoft Outlook",
                "category": "Email",
                "configured": ms_ok,
                "status": "ready_to_connect" if ms_ok else "not_configured",
                "required_env": ["MICROSOFT_CLIENT_ID", "MICROSOFT_CLIENT_SECRET"],
                "permissions": ["Mail.Read"],
            },
            {
                "id": "onedrive",
                "name": "OneDrive",
                "category": "Storage",
                "configured": ms_ok,
                "status": "ready_to_connect" if ms_ok else "not_configured",
                "required_env": ["MICROSOFT_CLIENT_ID", "MICROSOFT_CLIENT_SECRET"],
                "permissions": ["Files.Read"],
            },
            {
                "id": "dropbox",
                "name": "Dropbox",
                "category": "Storage",
                "configured": bool(settings.DROPBOX_CLIENT_ID and settings.DROPBOX_CLIENT_SECRET),
                "status": "ready_to_connect" if (settings.DROPBOX_CLIENT_ID and settings.DROPBOX_CLIENT_SECRET) else "not_configured",
                "required_env": ["DROPBOX_CLIENT_ID", "DROPBOX_CLIENT_SECRET"],
                "permissions": ["files.metadata.read"],
            },
            {
                "id": "notion",
                "name": "Notion",
                "category": "Workspace",
                "configured": bool(settings.NOTION_CLIENT_ID and settings.NOTION_CLIENT_SECRET),
                "status": "ready_to_connect" if (settings.NOTION_CLIENT_ID and settings.NOTION_CLIENT_SECRET) else "not_configured",
                "required_env": ["NOTION_CLIENT_ID", "NOTION_CLIENT_SECRET"],
                "permissions": ["read_content"],
            },
            {
                "id": "slack",
                "name": "Slack",
                "category": "Messaging",
                "configured": bool(settings.SLACK_CLIENT_ID and settings.SLACK_CLIENT_SECRET),
                "status": "ready_to_connect" if (settings.SLACK_CLIENT_ID and settings.SLACK_CLIENT_SECRET) else "not_configured",
                "required_env": ["SLACK_CLIENT_ID", "SLACK_CLIENT_SECRET"],
                "permissions": ["channels:read"],
            },
            {
                "id": "github",
                "name": "GitHub",
                "category": "Developer",
                "configured": bool(settings.GITHUB_CLIENT_ID and settings.GITHUB_CLIENT_SECRET),
                "status": "ready_to_connect" if (settings.GITHUB_CLIENT_ID and settings.GITHUB_CLIENT_SECRET) else "not_configured",
                "required_env": ["GITHUB_CLIENT_ID", "GITHUB_CLIENT_SECRET"],
                "permissions": ["read:user", "repo:status"],
            },
        ]
    }
