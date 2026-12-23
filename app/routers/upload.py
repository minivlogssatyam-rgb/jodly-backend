import os, uuid
from fastapi import APIRouter, Depends, UploadFile, File
from ..auth import current_user
from ..models import User

router = APIRouter(tags=["upload"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload(file: UploadFile = File(...), _: User = Depends(current_user)):
    ext = os.path.splitext(file.filename or "")[1] or ".jpg"
        name = f"{uuid.uuid4().hex}{ext}"
            path = os.path.join(UPLOAD_DIR, name)
                with open(path, "wb") as f:
                        f.write(await file.read())
                            return {"url": f"/uploads/{name}"}