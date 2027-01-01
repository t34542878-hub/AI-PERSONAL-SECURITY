from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import MemoryItem, User
from ..schemas import MemoryCreate, MemoryUpdate
from ..security import get_current_user

router = APIRouter(prefix="/memory", tags=["memory"])


def _serialize(m: MemoryItem) -> dict:
    return {
        "id": m.id,
        "category": m.category,
        "title": m.title,
        "content": m.content,
        "allow_ai_access": m.allow_ai_access,
        "created_at": m.created_at.isoformat(),
        "updated_at": m.updated_at.isoformat(),
    }


@router.get("")
def list_memories(
    q: str = Query(default="", max_length=120),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(MemoryItem).filter(MemoryItem.user_id == current_user.id)
    if q.strip():
        like = f"%{q.strip()}%"
        query = query.filter(
            (MemoryItem.title.ilike(like)) | (MemoryItem.content.ilike(like))
        )
    items = query.order_by(MemoryItem.updated_at.desc()).all()
    return {"memories": [_serialize(i) for i in items]}


@router.post("", status_code=201)
def create_memory(
    payload: MemoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = MemoryItem(
        user_id=current_user.id,
        category=payload.category.strip(),
        title=payload.title.strip(),
        content=payload.content.strip(),
        allow_ai_access=payload.allow_ai_access,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return _serialize(item)


@router.patch("/{memory_id}")
def update_memory(
    memory_id: int,
    payload: MemoryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(MemoryItem)
        .filter(MemoryItem.id == memory_id, MemoryItem.user_id == current_user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Memory item not found.")
    if payload.category is not None:
        item.category = payload.category.strip()
    if payload.title is not None:
        item.title = payload.title.strip()
    if payload.content is not None:
        item.content = payload.content.strip()
    if payload.allow_ai_access is not None:
        item.allow_ai_access = payload.allow_ai_access
    db.commit()
    db.refresh(item)
    return _serialize(item)


@router.delete("/{memory_id}")
def delete_memory(
    memory_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(MemoryItem)
        .filter(MemoryItem.id == memory_id, MemoryItem.user_id == current_user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Memory item not found.")
    db.delete(item)
    db.commit()
    return {"status": "deleted", "id": memory_id}
