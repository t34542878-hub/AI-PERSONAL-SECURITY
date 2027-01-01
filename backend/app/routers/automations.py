from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import AutomationWorkflow, User
from ..schemas import AutomationCreate
from ..security import get_current_user

router = APIRouter(prefix="/automations", tags=["automations"])


def _serialize(a: AutomationWorkflow) -> dict:
    return {
        "id": a.id,
        "name": a.name,
        "trigger_type": a.trigger_type,
        "trigger_config": a.trigger_config,
        "action_description": a.action_description,
        "is_active": a.is_active,
        "last_run_at": a.last_run_at.isoformat() if a.last_run_at else None,
        "created_at": a.created_at.isoformat(),
    }


@router.get("")
def list_automations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (
        db.query(AutomationWorkflow)
        .filter(AutomationWorkflow.user_id == current_user.id)
        .order_by(AutomationWorkflow.created_at.desc())
        .all()
    )
    return {"automations": [_serialize(i) for i in items]}


@router.post("", status_code=201)
def create_automation(
    payload: AutomationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = AutomationWorkflow(
        user_id=current_user.id,
        name=payload.name.strip(),
        trigger_type=payload.trigger_type,
        trigger_config=payload.trigger_config.strip(),
        action_description=payload.action_description.strip(),
        is_active=True,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return _serialize(item)


@router.post("/{automation_id}/toggle")
def toggle_automation(
    automation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(AutomationWorkflow)
        .filter(
            AutomationWorkflow.id == automation_id,
            AutomationWorkflow.user_id == current_user.id,
        )
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Automation not found.")
    item.is_active = not item.is_active
    db.commit()
    db.refresh(item)
    return _serialize(item)


@router.delete("/{automation_id}")
def delete_automation(
    automation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(AutomationWorkflow)
        .filter(
            AutomationWorkflow.id == automation_id,
            AutomationWorkflow.user_id == current_user.id,
        )
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Automation not found.")
    db.delete(item)
    db.commit()
    return {"status": "deleted", "id": automation_id}
