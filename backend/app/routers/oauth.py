import hmac
import secrets
import time
from typing import Dict, Optional
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import User
from ..security import create_session, hash_password

router = APIRouter(prefix="/auth/oauth", tags=["oauth"])

# Server-side CSRF state store: state -> (provider, expires_at)
_OAUTH_STATES: Dict[str, tuple[str, float]] = {}
_STATE_TTL_SECONDS = 600


def _cleanup_states() -> None:
    now = time.time()
    expired = [k for k, (_, exp) in _OAUTH_STATES.items() if exp < now]
    for k in expired:
        _OAUTH_STATES.pop(k, None)


def _callback_url(request: Request, provider: str) -> str:
    if settings.OAUTH_REDIRECT_BASE:
        base = settings.OAUTH_REDIRECT_BASE
    else:
        base = str(request.base_url).rstrip("/")
    return f"{base}/api/v1/auth/oauth/{provider}/callback"


def _is_configured(provider: str) -> bool:
    if provider == "google":
        return bool(settings.GOOGLE_CLIENT_ID and settings.GOOGLE_CLIENT_SECRET)
    if provider == "github":
        return bool(settings.GITHUB_CLIENT_ID and settings.GITHUB_CLIENT_SECRET)
    return False


@router.get("/providers")
def oauth_providers():
    return {
        "google": {"configured": _is_configured("google")},
        "github": {"configured": _is_configured("github")},
    }


@router.get("/{provider}/login")
def oauth_login(provider: str, request: Request):
    if provider not in ("google", "github"):
        raise HTTPException(status_code=404, detail="Unsupported OAuth provider.")
    if not _is_configured(provider):
        raise HTTPException(
            status_code=503,
            detail=f"{provider.title()} OAuth is not configured on this server.",
        )

    _cleanup_states()
    state = secrets.token_urlsafe(32)
    _OAUTH_STATES[state] = (provider, time.time() + _STATE_TTL_SECONDS)
    redirect_uri = _callback_url(request, provider)

    if provider == "google":
        params = urlencode({
            "client_id": settings.GOOGLE_CLIENT_ID,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "access_type": "online",
            "prompt": "select_account",
        })
        auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?{params}"
    else:
        params = urlencode({
            "client_id": settings.GITHUB_CLIENT_ID,
            "redirect_uri": redirect_uri,
            "scope": "read:user user:email",
            "state": state,
        })
        auth_url = f"https://github.com/login/oauth/authorize?{params}"

    response = RedirectResponse(url=auth_url, status_code=302)
    response.set_cookie(
        key="aps_oauth_state",
        value=state,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax",
        max_age=_STATE_TTL_SECONDS,
    )
    return response


@router.get("/{provider}/callback")
async def oauth_callback(
    provider: str,
    request: Request,
    code: Optional[str] = None,
    state: Optional[str] = None,
    error: Optional[str] = None,
    db: Session = Depends(get_db),
):
    login_page = f"{settings.APP_PUBLIC_URL}/login"
    if provider not in ("google", "github"):
        raise HTTPException(status_code=404, detail="Unsupported OAuth provider.")
    if error:
        return RedirectResponse(url=f"{login_page}?oauth_error={error}", status_code=302)
    if not code or not state:
        return RedirectResponse(url=f"{login_page}?oauth_error=missing_code_or_state", status_code=302)

    _cleanup_states()
    cookie_state = request.cookies.get("aps_oauth_state", "")
    stored = _OAUTH_STATES.pop(state, None)
    if (
        not stored
        or stored[0] != provider
        or (cookie_state and not hmac.compare_digest(cookie_state, state))
    ):
        return RedirectResponse(url=f"{login_page}?oauth_error=invalid_state", status_code=302)

    if not _is_configured(provider):
        return RedirectResponse(url=f"{login_page}?oauth_error=not_configured", status_code=302)

    redirect_uri = _callback_url(request, provider)
    email: Optional[str] = None
    full_name: str = ""

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            if provider == "google":
                tok = await client.post(
                    "https://oauth2.googleapis.com/token",
                    data={
                        "code": code,
                        "client_id": settings.GOOGLE_CLIENT_ID,
                        "client_secret": settings.GOOGLE_CLIENT_SECRET,
                        "redirect_uri": redirect_uri,
                        "grant_type": "authorization_code",
                    },
                )
                tok.raise_for_status()
                access_token = tok.json().get("access_token")
                if not access_token:
                    return RedirectResponse(url=f"{login_page}?oauth_error=token_exchange_failed", status_code=302)
                prof = await client.get(
                    "https://openidconnect.googleapis.com/v1/userinfo",
                    headers={"Authorization": f"Bearer {access_token}"},
                )
                prof.raise_for_status()
                data = prof.json()
                if not data.get("email") or data.get("email_verified") is False:
                    return RedirectResponse(url=f"{login_page}?oauth_error=email_not_verified", status_code=302)
                email = str(data["email"]).strip().lower()
                full_name = str(data.get("name") or email.split("@")[0])[:120]
            else:
                tok = await client.post(
                    "https://github.com/login/oauth/access_token",
                    headers={"Accept": "application/json"},
                    data={
                        "client_id": settings.GITHUB_CLIENT_ID,
                        "client_secret": settings.GITHUB_CLIENT_SECRET,
                        "code": code,
                        "redirect_uri": redirect_uri,
                    },
                )
                tok.raise_for_status()
                access_token = tok.json().get("access_token")
                if not access_token:
                    return RedirectResponse(url=f"{login_page}?oauth_error=token_exchange_failed", status_code=302)
                headers = {
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/vnd.github+json",
                }
                prof = await client.get("https://api.github.com/user", headers=headers)
                prof.raise_for_status()
                data = prof.json()
                full_name = str(data.get("name") or data.get("login") or "GitHub User")[:120]
                raw_email = data.get("email")
                if not raw_email:
                    emails_res = await client.get("https://api.github.com/user/emails", headers=headers)
                    emails_res.raise_for_status()
                    for entry in emails_res.json():
                        if entry.get("primary") and entry.get("verified"):
                            raw_email = entry.get("email")
                            break
                if not raw_email:
                    return RedirectResponse(url=f"{login_page}?oauth_error=no_verified_email", status_code=302)
                email = str(raw_email).strip().lower()
    except Exception:
        return RedirectResponse(url=f"{login_page}?oauth_error=oauth_exchange_failed", status_code=302)

    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(
            email=email,
            full_name=full_name,
            password_hash=hash_password(secrets.token_urlsafe(32)),
            preferred_language="ta",
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    session_token = create_session(db, user, f"{provider.title()} OAuth")
    resp = RedirectResponse(url=f"{login_page}?oauth_token={session_token}", status_code=302)
    resp.delete_cookie("aps_oauth_state")
    return resp
