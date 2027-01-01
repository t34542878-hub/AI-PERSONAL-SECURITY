import base64
import ipaddress
import socket
from typing import Dict, List
import httpx

from .config import settings


def is_public_ip(ip_str: str) -> bool:
    try:
        ip = ipaddress.ip_address(ip_str.strip())
        return not (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast)
    except ValueError:
        return False


def resolve_domain_dns(domain: str) -> Dict:
    clean = domain.strip().lower().removeprefix("https://").removeprefix("http://").split("/")[0]
    if not clean or any(c in clean for c in (" ", ";", "&", "|")):
        return {"domain": clean, "resolved": False, "addresses": [], "error": "Invalid domain name."}
    try:
        infos = socket.getaddrinfo(clean, None)
        addrs = sorted({info[4][0] for info in infos})
        public_addrs = [a for a in addrs if is_public_ip(a)]
        return {
            "domain": clean,
            "resolved": True,
            "addresses": addrs,
            "public_count": len(public_addrs),
            "private_or_reserved_count": len(addrs) - len(public_addrs),
        }
    except Exception as exc:
        return {"domain": clean, "resolved": False, "addresses": [], "error": str(exc)}


async def check_virustotal_url(url: str) -> Dict:
    if not settings.VIRUSTOTAL_API_KEY:
        return {"provider": "virustotal", "status": "not_configured", "message": "VIRUSTOTAL_API_KEY is not set."}
    url_id = base64.urlsafe_b64encode(url.encode("utf-8")).decode("utf-8").strip("=")
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.get(
                f"https://www.virustotal.com/api/v3/urls/{url_id}",
                headers={"x-apikey": settings.VIRUSTOTAL_API_KEY},
            )
            if r.status_code == 404:
                return {"provider": "virustotal", "status": "not_found", "message": "URL not previously indexed in VirusTotal."}
            r.raise_for_status()
            stats = r.json()["data"]["attributes"]["last_analysis_stats"]
            return {"provider": "virustotal", "status": "ok", "stats": stats}
    except Exception as exc:
        return {"provider": "virustotal", "status": "error", "message": str(exc)}


async def check_safe_browsing(url: str) -> Dict:
    if not settings.SAFE_BROWSING_API_KEY:
        return {"provider": "safe_browsing", "status": "not_configured", "message": "SAFE_BROWSING_API_KEY is not set."}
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
                        "threatEntries": [{"url": url}],
                    },
                },
            )
            r.raise_for_status()
            matches = r.json().get("matches", [])
            return {"provider": "safe_browsing", "status": "ok", "matches": matches}
    except Exception as exc:
        return {"provider": "safe_browsing", "status": "error", "message": str(exc)}


async def check_ip_reputation(ip_str: str) -> Dict:
    ip_clean = ip_str.strip()
    if not is_public_ip(ip_clean):
        return {
            "ip": ip_clean,
            "allowed": False,
            "status": "blocked_non_public_ip",
            "message": "Private, loopback, or reserved IP addresses are blocked from external lookup (SSRF guard).",
            "results": [],
        }

    results: List[Dict] = []
    if settings.ABUSEIPDB_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                r = await client.get(
                    "https://api.abuseipdb.com/api/v2/check",
                    params={"ipAddress": ip_clean, "maxAgeInDays": "90"},
                    headers={"Key": settings.ABUSEIPDB_API_KEY, "Accept": "application/json"},
                )
                r.raise_for_status()
                results.append({"provider": "abuseipdb", "status": "ok", "data": r.json().get("data", {})})
        except Exception as exc:
            results.append({"provider": "abuseipdb", "status": "error", "message": str(exc)})
    else:
        results.append({"provider": "abuseipdb", "status": "not_configured", "message": "ABUSEIPDB_API_KEY is not set."})

    if settings.IPINFO_TOKEN:
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                r = await client.get(
                    f"https://ipinfo.io/{ip_clean}/json",
                    params={"token": settings.IPINFO_TOKEN},
                )
                r.raise_for_status()
                results.append({"provider": "ipinfo", "status": "ok", "data": r.json()})
        except Exception as exc:
            results.append({"provider": "ipinfo", "status": "error", "message": str(exc)})
    else:
        results.append({"provider": "ipinfo", "status": "not_configured", "message": "IPINFO_TOKEN is not set."})

    return {"ip": ip_clean, "allowed": True, "status": "ok", "results": results}


async def check_hibp_breach(email: str) -> Dict:
    if not settings.HIBP_API_KEY:
        return {"provider": "hibp", "status": "not_configured", "message": "HIBP_API_KEY is not set."}
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.get(
                f"https://haveibeenpwned.com/api/v3/breachedaccount/{email.strip()}",
                headers={"hibp-api-key": settings.HIBP_API_KEY, "user-agent": "AI-Personal-Security/2.0"},
            )
            if r.status_code == 404:
                return {"provider": "hibp", "status": "ok", "breached": False, "breaches": []}
            r.raise_for_status()
            return {"provider": "hibp", "status": "ok", "breached": True, "breaches": r.json()}
    except Exception as exc:
        return {"provider": "hibp", "status": "error", "message": str(exc)}
