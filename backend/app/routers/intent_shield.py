from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import IntentAction, User
from ..schemas import IntentActionCreate, IntentDecisionRequest
from ..security import get_current_user

router = APIRouter(prefix="/intent-shield", tags=["intent-shield"])


def _estimate_risk(data_accessed: str, expected_changes: str) -> str:
    combined = f"{data_accessed} {expected_changes}".lower()
    if any(k in combined for k in ("delete", "payment", "transfer", "password", "token", "public")):
        return "HIGH"
    if any(k in combined for k in ("share", "email", "upload", "modify", "write", "external")):
        return "MEDIUM"
    return "LOW"


def _serialize(item: IntentAction) -> dict:
    return {
        "id": item.id,
        "title": item.title,
        "user_intent": item.user_intent,
        "target_resource": item.target_resource,
        "data_accessed": item.data_accessed,
        "expected_changes": item.expected_changes,
        "risk_level": item.risk_level,
        "status": item.status,
        "verification_note": item.verification_note,
        "created_at": item.created_at.isoformat(),
        "decided_at": item.decided_at.isoformat() if item.decided_at else None,
    }


@router.get("/actions")
def list_actions(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (
        db.query(IntentAction)
        .filter(IntentAction.user_id == current_user.id)
        .order_by(IntentAction.created_at.desc())
        .all()
    )
    return {"actions": [_serialize(i) for i in items]}


@router.post("/actions", status_code=201)
def propose_action(
    payload: IntentActionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    risk = _estimate_risk(payload.data_accessed, payload.expected_changes)
    item = IntentAction(
        user_id=current_user.id,
        title=payload.title.strip(),
        user_intent=payload.user_intent.strip(),
        target_resource=payload.target_resource.strip(),
        data_accessed=payload.data_accessed.strip(),
        expected_changes=payload.expected_changes.strip(),
        risk_level=risk,
        status="pending_approval",
        verification_note="Awaiting explicit user approval before execution.",
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return _serialize(item)


@router.post("/actions/{action_id}/decide")
def decide_action(
    action_id: int,
    payload: IntentDecisionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(IntentAction)
        .filter(IntentAction.id == action_id, IntentAction.user_id == current_user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Intent Shield action not found.")
    if item.status != "pending_approval":
        raise HTTPException(status_code=400, detail="Action has already been decided.")

    item.decided_at = datetime.now(timezone.utc)
    if payload.decision == "approve":
        item.status = "approved"
        item.verification_note = (
            "Approved by user. External side effects remain blocked until the corresponding "
            "integration connector is configured."
        )
    else:
        item.status = "cancelled"
        item.verification_note = "Cancelled by user. No changes were executed."

    db.commit()
    db.refresh(item)
    return _serialize(item)
