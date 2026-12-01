from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.core.config import UPLOAD_DIR, MAX_UPLOAD_MB
from app.services.inspection_service import run_inspection

router = APIRouter(prefix="/api/inspections", tags=["Inspections"])
ALLOWED = {".jpg", ".jpeg", ".png"}

@router.post("/upload")
async def upload_for_inspection(category: str = Form(...), file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED:
        raise HTTPException(400, "Only JPG, JPEG and PNG files are accepted")
    content = await file.read()
    if len(content) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"File exceeds {MAX_UPLOAD_MB} MB")
    saved = UPLOAD_DIR / f"{uuid4().hex}{suffix}"
    saved.write_bytes(content)
    result = run_inspection(str(saved), category)
    return {"filename": saved.name, "original_filename": file.filename, **result}
