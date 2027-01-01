from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..ai_providers import generate_reply, list_models_with_status
from ..database import get_db
from ..models import Conversation, MemoryItem, Message, User
from ..schemas import ChatRequest
from ..security import get_current_user

router = APIRouter(prefix="/ai", tags=["ai"])


@router.get("/models")
def get_models():
    return {"models": list_models_with_status()}


@router.get("/conversations")
def list_conversations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    convs = (
        db.query(Conversation)
        .filter(Conversation.user_id == current_user.id)
        .order_by(Conversation.created_at.desc())
        .all()
    )
    return {
        "conversations": [
            {
                "id": c.id,
                "title": c.title,
                "model_id": c.model_id,
                "created_at": c.created_at.isoformat(),
            }
            for c in convs
        ]
    }


@router.get("/conversations/{conversation_id}/messages")
def get_messages(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    msgs = (
        db.query(Message)
        .filter(Message.conversation_id == conv.id, Message.user_id == current_user.id)
        .order_by(Message.created_at.asc())
        .all()
    )
    return {
        "conversation": {"id": conv.id, "title": conv.title, "model_id": conv.model_id},
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "provider_status": m.provider_status,
                "created_at": m.created_at.isoformat(),
            }
            for m in msgs
        ],
    }


@router.post("/chat")
async def chat(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.conversation_id:
        conv = (
            db.query(Conversation)
            .filter(
                Conversation.id == payload.conversation_id,
                Conversation.user_id == current_user.id,
            )
            .first()
        )
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found.")
    else:
        title = payload.message.strip()[:60] or "New Conversation"
        conv = Conversation(
            user_id=current_user.id,
            title=title,
            model_id=payload.model_id,
        )
        db.add(conv)
        db.commit()
        db.refresh(conv)

    user_msg = Message(
        conversation_id=conv.id,
        user_id=current_user.id,
        role="user",
        content=payload.message.strip(),
        provider_status="ok",
    )
    db.add(user_msg)
    db.commit()

    memories = (
        db.query(MemoryItem)
        .filter(MemoryItem.user_id == current_user.id, MemoryItem.allow_ai_access.is_(True))
        .limit(10)
        .all()
    )
    memory_context = "\n".join(f"- {m.title}: {m.content}" for m in memories)

    reply_text, provider_status = await generate_reply(
        model_id=payload.model_id,
        user_message=payload.message.strip(),
        language=current_user.preferred_language,
        memory_context=memory_context,
    )

    ai_msg = Message(
        conversation_id=conv.id,
        user_id=current_user.id,
        role="assistant",
        content=reply_text,
        provider_status=provider_status,
    )
    db.add(ai_msg)
    db.commit()
    db.refresh(ai_msg)

    return {
        "conversation_id": conv.id,
        "model_id": payload.model_id,
        "reply": reply_text,
        "provider_status": provider_status,
        "created_at": ai_msg.created_at.isoformat(),
    }
