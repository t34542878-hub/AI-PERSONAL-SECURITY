from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from ..cyber_intel import (
    check_hibp_breach,
    check_ip_reputation,
    check_safe_browsing,
    check_virustotal_url,
    resolve_domain_dns,
)
from ..models import User
from ..security import get_current_user

router = APIRouter(prefix="/network-security", tags=["network-security"])


class DomainRequest(BaseModel):
    domain: str = Field(..., min_length=3, max_length=255)


class IPRequest(BaseModel):
    ip: str = Field(..., min_length=3, max_length=64)


class UrlIntelRequest(BaseModel):
    url: str = Field(..., min_length=4, max_length=2000)


class BreachRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)


@router.post("/dns-check")
def dns_check(payload: DomainRequest, current_user: User = Depends(get_current_user)):
    return resolve_domain_dns(payload.domain)


@router.post("/ip-reputation")
async def ip_reputation(payload: IPRequest, current_user: User = Depends(get_current_user)):
    return await check_ip_reputation(payload.ip)


@router.post("/url-intel")
async def url_intel(payload: UrlIntelRequest, current_user: User = Depends(get_current_user)):
    vt = await check_virustotal_url(payload.url)
    sb = await check_safe_browsing(payload.url)
    return {"url": payload.url, "virustotal": vt, "safe_browsing": sb}


@router.post("/breach-check")
async def breach_check(payload: BreachRequest, current_user: User = Depends(get_current_user)):
    return await check_hibp_breach(payload.email)
