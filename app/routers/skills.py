from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Skill, User
from ..schemas import SkillIn
from ..auth import current_user

router = APIRouter(prefix="/skills", tags=["skills"])


@router.get("")
def browse(q: str = Query(""), db: Session = Depends(get_db),
           _: User = Depends(current_user)):
               query = db.query(Skill)
                   if q:
                           query = query.filter((Skill.name.ilike(f"%{q}%"))
                                                        | (Skill.category.ilike(f"%{q}%")))
                                                            rows = query.order_by(Skill.created_at.desc()).limit(200).all()
                                                                out = []
                                                                    for s in rows:
                                                                            owner = db.query(User).filter(User.id == s.user_id).first()
                                                                                    out.append({"id": s.id, "user_id": s.user_id, "name": s.name,
                                                                                                        "category": s.category, "level": s.level,
                                                                                                                            "owner_name": owner.full_name if owner else "User",
                                                                                                                                                "owner_username": owner.username if owner else ""})
                                                                                                                                                    return out


                                                                                                                                                    @router.post("")
                                                                                                                                                    def add(body: SkillIn, db: Session = Depends(get_db),
                                                                                                                                                            user: User = Depends(current_user)):
                                                                                                                                                                s = Skill(user_id=user.id, name=body.name.strip(),
                                                                                                                                                                              category=body.category, level=body.level)
                                                                                                                                                                                  db.add(s); db.commit(); db.refresh(s)
                                                                                                                                                                                      return {"id": s.id}