from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..agents import AGENTS_CATALOG, get_agent
from ..database import get_db
from ..models import AgentRun, User
from ..schemas import AgentRunRequest
from ..security import get_current_user

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("")
def list_agents():
    return {"agents": AGENTS_CATALOG}


@router.get("/runs")
def list_runs(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    runs = (
        db.query(AgentRun)
        .filter(AgentRun.user_id == current_user.id)
        .order_by(AgentRun.created_at.desc())
        .limit(50)
        .all()
    )
    return {
        "runs": [
            {
                "id": r.id,
                "agent_id": r.agent_id,
                "goal": r.goal,
                "lifecycle_stage": r.lifecycle_stage,
                "status": r.status,
                "result_summary": r.result_summary,
                "created_at": r.created_at.isoformat(),
            }
            for r in runs
        ]
    }


@router.post("/run", status_code=201)
def run_agent(
    payload: AgentRunRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    agent = get_agent(payload.agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Unknown agent ID.")
    summary = (
        f"[{agent['name']}] Planned lifecycle "
        "UNDERSTAND → PLAN → CHECK_PERMISSIONS → EXECUTE → VERIFY → REPORT "
        f"for goal: '{payload.goal.strip()[:160]}'. "
        "High-impact external actions require AI Intent Shield approval."
    )
    run = AgentRun(
        user_id=current_user.id,
        agent_id=agent["id"],
        goal=payload.goal.strip(),
        lifecycle_stage="REPORT",
        status="completed",
        result_summary=summary,
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return {
        "id": run.id,
        "agent_id": run.agent_id,
        "agent_name": agent["name"],
        "goal": run.goal,
        "lifecycle_stage": run.lifecycle_stage,
        "status": run.status,
        "result_summary": run.result_summary,
        "created_at": run.created_at.isoformat(),
    }
