from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..auth import current_user
from ..schemas import UserOut

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: int, db: Session = Depends(get_db),
             _: User = Depends(current_user)):
                 u = db.query(User).filter(User.id == user_id).first()
                     if not u:
                             raise HTTPException(status_code=404, detail="Not found")
                                 return u


                                 @router.get("/search/list")
                                 def search_users(q: str = Query(..., min_length=1),
                                                  db: Session = Depends(get_db),
                                                                   _: User = Depends(current_user)):
                                                                       like = f"%{q}%"
                                                                           rows = db.query(User).filter(
                                                                                   (User.full_name.ilike(like)) | (User.username.ilike(like))
                                                                                       ).limit(20).all()
                                                                                           return [{"id": u.id, "full_name": u.full_name,
                                                                                                        "username": u.username, "xp": u.xp, "level": u.level} for u in rows]