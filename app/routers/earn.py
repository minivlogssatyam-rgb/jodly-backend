from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Opportunity, Application, User
from ..schemas import OpportunityIn, ApplicationIn
from ..auth import current_user

router = APIRouter(prefix="/earn", tags=["earn"])


@router.get("/opportunities")
def browse(db: Session = Depends(get_db), _: User = Depends(current_user)):
    rows = db.query(Opportunity).order_by(Opportunity.created_at.desc()).limit(200).all()
        out = []
            for o in rows:
                    owner = db.query(User).filter(User.id == o.user_id).first()
                            out.append({"id": o.id, "user_id": o.user_id, "title": o.title,
                                                "description": o.description or "", "category": o.category,
                                                                    "location": o.location or "", "budget": o.budget,
                                                                                        "owner_name": owner.full_name if owner else "User",
                                                                                                            "owner_username": owner.username if owner else ""})
                                                                                                                return out


                                                                                                                @router.post("/opportunities")
                                                                                                                def post(body: OpportunityIn, db: Session = Depends(get_db),
                                                                                                                         user: User = Depends(current_user)):
                                                                                                                             o = Opportunity(user_id=user.id, title=body.title.strip(),
                                                                                                                                                 description=body.description, category=body.category,
                                                                                                                                                                     location=body.location, budget=body.budget)
                                                                                                                                                                         db.add(o); db.commit(); db.refresh(o)
                                                                                                                                                                             return {"id": o.id}


                                                                                                                                                                             @router.post("/opportunities/{oid}/apply")
                                                                                                                                                                             def apply(oid: int, body: ApplicationIn, db: Session = Depends(get_db),
                                                                                                                                                                                       user: User = Depends(current_user)):
                                                                                                                                                                                           a = Application(opportunity_id=oid, user_id=user.id, message=body.message.strip())
                                                                                                                                                                                               db.add(a); db.commit(); db.refresh(a)
                                                                                                                                                                                                   return {"id": a.id}