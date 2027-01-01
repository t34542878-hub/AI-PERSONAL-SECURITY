import json
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import SecurityScan, User
from ..scanner import analyze_content
from ..schemas import ScanRequest, ScanResponse
from ..security import get_current_user

router = APIRouter(prefix="/scanner", tags=["scanner"])


def _to_response(scan: SecurityScan) -> ScanResponse:
    return ScanResponse(
        id=scan.id,
        scan_type=scan.scan_type,
        target_preview=scan.target_preview,
        risk_level=scan.risk_level,
        confidence=scan.confidence,
        summary=scan.summary,
        evidence=json.loads(scan.evidence_json),
        recommendations=json.loads(scan.recommendations_json),
        reputation_checked=scan.reputation_checked,
        created_at=scan.created_at,
    )


@router.post("/analyze", response_model=ScanResponse)
def run_scan(
    payload: ScanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = analyze_content(payload.scan_type, payload.content)
    preview = payload.content.strip().replace("\n", " ")[:240]
    scan = SecurityScan(
        user_id=current_user.id,
        scan_type=payload.scan_type,
        target_preview=preview,
        risk_level=result["risk_level"],
        confidence=result["confidence"],
        summary=result["summary"],
        evidence_json=json.dumps(result["evidence"]),
        recommendations_json=json.dumps(result["recommendations"]),
        reputation_checked=result["reputation_checked"],
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    return _to_response(scan)


@router.get("/history", response_model=List[ScanResponse])
def scan_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    scans = (
        db.query(SecurityScan)
        .filter(SecurityScan.user_id == current_user.id)
        .order_by(SecurityScan.created_at.desc())
        .limit(50)
        .all()
    )
    return [_to_response(s) for s in scans]
