from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Business, User
from ..schemas import BusinessIn
from ..auth import current_user

router = APIRouter(prefix="/local", tags=["local"])


@router.get("/businesses")
def browse(db: Session = Depends(get_db), _: User = Depends(current_user)):
    rows = db.query(Business).order_by(Business.created_at.desc()).limit(200).all()
        out = []
            for b in rows:
                    owner = db.query(User).filter(User.id == b.user_id).first()
                            out.append({"id": b.id, "user_id": b.user_id, "name": b.name,
                                                "category": b.category, "description": b.description or "",
                                                                    "address": b.address or "", "phone": b.phone or "",
                                                                                        "owner_name": owner.full_name if owner else "User"})
                                                                                            return out


                                                                                            @router.post("/businesses")
                                                                                            def add(body: BusinessIn, db: Session = Depends(get_db),
                                                                                                    user: User = Depends(current_user)):
                                                                                                        b = Business(user_id=user.id, name=body.name.strip(),
                                                                                                                         category=body.category, description=body.description,
                                                                                                                                          address=body.address, phone=body.phone)
                                                                                                                                              db.add(b); db.commit(); db.refresh(b)
                                                                                                                                                  return {"id": b.id}