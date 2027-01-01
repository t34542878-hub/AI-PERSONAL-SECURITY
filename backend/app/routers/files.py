import hashlib
import re
import secrets
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import UploadedFile, User
from ..security import get_current_user

router = APIRouter(prefix="/files", tags=["files"])

ALLOWED_EXTENSIONS = {
    ".pdf", ".docx", ".xlsx", ".pptx", ".csv", ".txt", ".md", ".json",
    ".png", ".jpg", ".jpeg", ".webp",
}


def _safe_filename(name: str) -> str:
    base = Path(name).name
    return re.sub(r"[^A-Za-z0-9._-]", "_", base)[:160] or "file"


def _user_dir(user_id: int) -> Path:
    d = settings.UPLOAD_DIR / f"user_{user_id}"
    d.mkdir(parents=True, exist_ok=True)
    return d


@router.get("")
def list_files(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    files = (
        db.query(UploadedFile)
        .filter(UploadedFile.user_id == current_user.id)
        .order_by(UploadedFile.created_at.desc())
        .all()
    )
    return {
        "files": [
            {
                "id": f.id,
                "original_name": f.original_name,
                "content_type": f.content_type,
                "size_bytes": f.size_bytes,
                "sha256": f.sha256,
                "category": f.category,
                "is_duplicate": f.is_duplicate,
                "created_at": f.created_at.isoformat(),
            }
            for f in files
        ]
    }


@router.post("/upload", status_code=201)
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    safe_name = _safe_filename(file.filename or "upload.txt")
    ext = Path(safe_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File type '{ext or 'unknown'}' is not allowed.",
        )

    data = await file.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if len(data) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds the maximum allowed size of {settings.MAX_UPLOAD_MB} MB.",
        )

    sha256 = hashlib.sha256(data).hexdigest()
    existing = (
        db.query(UploadedFile)
        .filter(UploadedFile.user_id == current_user.id, UploadedFile.sha256 == sha256)
        .first()
    )
    stored_name = f"{secrets.token_hex(12)}{ext}"
    dest = _user_dir(current_user.id) / stored_name
    dest.write_bytes(data)

    category = "image" if ext in {".png", ".jpg", ".jpeg", ".webp"} else "document"
    record = UploadedFile(
        user_id=current_user.id,
        original_name=safe_name,
        stored_name=stored_name,
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(data),
        sha256=sha256,
        category=category,
        is_duplicate=existing is not None,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {
        "id": record.id,
        "original_name": record.original_name,
        "size_bytes": record.size_bytes,
        "sha256": record.sha256,
        "is_duplicate": record.is_duplicate,
        "category": record.category,
        "created_at": record.created_at.isoformat(),
    }


@router.get("/{file_id}/download")
def download_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = (
        db.query(UploadedFile)
        .filter(UploadedFile.id == file_id, UploadedFile.user_id == current_user.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="File not found.")
    path = _user_dir(current_user.id) / record.stored_name
    if not path.exists():
        raise HTTPException(status_code=404, detail="Stored file missing on disk.")
    return FileResponse(path, filename=record.original_name, media_type=record.content_type)


@router.delete("/{file_id}")
def delete_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = (
        db.query(UploadedFile)
        .filter(UploadedFile.id == file_id, UploadedFile.user_id == current_user.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="File not found.")
    path = _user_dir(current_user.id) / record.stored_name
    if path.exists():
        path.unlink()
    db.delete(record)
    db.commit()
    return {"status": "deleted", "id": file_id}
