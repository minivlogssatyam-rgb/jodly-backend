from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import CreatorContent, User
from ..auth import current_user

router = APIRouter(prefix="/creator", tags=["creator"])


@router.get("/content")
def mine(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = db.query(CreatorContent).filter(
            CreatorContent.user_id == user.id).order_by(
                    CreatorContent.created_at.desc()).all()
                        return [{"id": c.id, "title": c.title, "description": c.description or "",
                                     "content_type": c.content_type, "views": c.views,
                                                  "likes": c.likes} for c in rows]


                                                  @router.post("/content")
                                                  def add(body: dict, db: Session = Depends(get_db),
                                                          user: User = Depends(current_user)):
                                                              c = CreatorContent(user_id=user.id, title=body.get("title", "").strip(),
                                                                                     description=body.get("description", ""),
                                                                                                            content_type=body.get("content_type", "Article"))
                                                                                                                db.add(c); db.commit(); db.refresh(c)
                                                                                                                    return {"id": c.id}