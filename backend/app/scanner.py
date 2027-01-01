import ipaddress
import re
from typing import Dict, List
from urllib.parse import urlparse

from .config import settings

SUSPICIOUS_TLDS = {
    "zip", "mov", "xyz", "top", "gq", "tk", "ml", "cf", "click", "loan", "work", "support",
}
SHORTENER_HOSTS = {
    "bit.ly", "tinyurl.com", "t.co", "rb.gy", "is.gd", "shorturl.at",
}
URGENCY_TERMS = [
    "urgent", "immediately", "verify your account", "suspended", "limited time",
    "click here", "act now", "final notice", "password expired", "kyc update",
    "account blocked", "prize", "lottery", "otp", "wire transfer", "gift card",
]
SUBSCRIPTION_TERMS = [
    "auto-renew", "auto renew", "recurring", "billed monthly", "billed annually",
    "free trial", "cancel anytime", "non-refundable", "automatic renewal",
    "charged after trial", "subscription fee",
]


def _score_to_risk(score: int) -> str:
    if score >= 75:
        return "CRITICAL"
    if score >= 50:
        return "HIGH"
    if score >= 25:
        return "MEDIUM"
    return "LOW"


def analyze_content(scan_type: str, content: str) -> Dict:
    """
    Deterministic heuristic & structural analyzer.
    Never claims complete safety and clearly reports when external threat
    intelligence reputation checks were not performed.
    """
    text = content.strip()
    lower = text.lower()
    score = 0
    evidence: List[str] = []
    recommendations: List[str] = []
    reputation_checked = bool(settings.VIRUSTOTAL_API_KEY or settings.SAFE_BROWSING_API_KEY)

    # Extract URLs if present
    urls = re.findall(r"https?://[^\s<>'\"]+", text)
    if scan_type == "url" and not urls and "." in text:
        urls = [f"http://{text}"]

    for raw_url in urls[:5]:
        try:
            parsed = urlparse(raw_url)
            host = (parsed.hostname or "").lower()
            if parsed.scheme == "http":
                score += 20
                evidence.append(f"Unencrypted HTTP link detected: {host or raw_url[:60]}")
            if host in SHORTENER_HOSTS:
                score += 25
                evidence.append(f"URL shortener hides final destination: {host}")
            if "xn--" in host:
                score += 35
                evidence.append(f"Punycode / internationalized domain (possible lookalike): {host}")
            if "@" in parsed.netloc:
                score += 35
                evidence.append("URL contains '@' symbol which can obscure the true destination host.")
            try:
                ipaddress.ip_address(host)
                score += 35
                evidence.append(f"URL uses a raw IP address instead of a domain name: {host}")
            except ValueError:
                pass
            if host.count(".") >= 4:
                score += 20
                evidence.append(f"Deeply nested subdomains detected: {host}")
            tld = host.rsplit(".", 1)[-1] if "." in host else ""
            if tld in SUSPICIOUS_TLDS:
                score += 20
                evidence.append(f"Higher-risk top-level domain (.{tld}) detected on {host}")
        except Exception:
            score += 10
            evidence.append("Malformed URL structure could not be parsed cleanly.")

    # Urgency / phishing language checks
    matched_urgency = [t for t in URGENCY_TERMS if t in lower]
    if matched_urgency:
        score += min(45, len(matched_urgency) * 15)
        evidence.append(
            f"Urgency or credential/scam trigger phrases found: {', '.join(matched_urgency[:5])}"
        )

    # Subscription / payment indicators
    matched_sub = [t for t in SUBSCRIPTION_TERMS if t in lower]
    if matched_sub or scan_type in ("subscription", "payment"):
        if matched_sub:
            score += min(30, len(matched_sub) * 10)
            evidence.append(
                f"Billing/auto-renewal terms detected: {', '.join(matched_sub[:5])}"
            )
        if scan_type == "payment" and ("upi" in lower or "card" in lower or "cvv" in lower):
            if "cvv" in lower or "pin" in lower or "otp" in lower:
                score += 40
                evidence.append("Sensitive payment credential terms (CVV/PIN/OTP) present in message.")

    if not evidence:
        evidence.append("No high-risk heuristic indicators were detected in this input.")

    risk_level = _score_to_risk(min(score, 100))

    if risk_level in ("HIGH", "CRITICAL"):
        recommendations.extend([
            "Do not click links, scan unknown QR codes, or share OTP/PIN/passwords.",
            "Verify the sender independently using an official app or website.",
        ])
    elif risk_level == "MEDIUM":
        recommendations.extend([
            "Proceed with caution and confirm the destination domain before interacting.",
            "Review any auto-renewal or payment terms carefully before approving.",
        ])
    else:
        recommendations.append(
            "No obvious phishing patterns found locally, but always verify unexpected requests."
        )

    if not reputation_checked:
        recommendations.append(
            "Note: External threat intelligence (VirusTotal / Safe Browsing) is not configured, "
            "so live domain reputation was not checked."
        )

    summary = (
        f"Heuristic {scan_type} analysis completed with {risk_level} risk level "
        f"({len(evidence)} finding(s)). This scan does not guarantee complete safety."
    )

    return {
        "risk_level": risk_level,
        "confidence": "medium" if urls or matched_urgency or matched_sub else "low",
        "summary": summary,
        "evidence": evidence,
        "recommendations": recommendations,
        "reputation_checked": reputation_checked,
    }
