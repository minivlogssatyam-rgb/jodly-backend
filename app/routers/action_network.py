from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import ActionRequest, ActionOffer, User
from ..schemas import ActionRequestIn, ActionOfferIn
from ..auth import current_user

router = APIRouter(prefix="/action-network", tags=["action-network"])


@router.get("/requests")
def browse(db: Session = Depends(get_db), _: User = Depends(current_user)):
    rows = db.query(ActionRequest).filter(ActionRequest.status == "open").order_by(
        ActionRequest.created_at.desc()).limit(200).all()
    out = []
    for r in rows:
        owner = db.query(User).filter(User.id == r.user_id).first()
        out.append({
            "id": r.id, "user_id": r.user_id, "title": r.title,
            "description": r.description or "", "category": r.category,
            "status": r.status, "created_at": r.created_at.isoformat(),
            "owner_name": owner.full_name if owner else "User",
            "owner_username": owner.username if owner else "",
        })
    return out


@router.post("/requests")
def create(body: ActionRequestIn, db: Session = Depends(get_db),
           user: User = Depends(current_user)):
    r = ActionRequest(user_id=user.id, title=body.title.strip(),
                      description=body.description, category=body.category)
    db.add(r)
    db.commit()
    db.refresh(r)
    return {"id": r.id}


@router.get("/requests/{rid}/offers")
def offers(rid: int, db: Session = Depends(get_db),
           user: User = Depends(current_user)):
    r = db.query(ActionRequest).filter(ActionRequest.id == rid).first()
    if not r:
        raise HTTPException(404, "Not found")
    rows = db.query(ActionOffer).filter(ActionOffer.request_id == rid).all()
    out = []
    for o in rows:
        off = db.query(User).filter(User.id == o.user_id).first()
        out.append({
            "id": o.id, "message": o.message, "price": o.price,
            "status": o.status, "rating": o.rating,
            "offerer_name": off.full_name if off else "User",
            "offerer_username": off.username if off else "",
        })
    return out


@router.post("/requests/{rid}/offers")
def submit_offer(rid: int, body: ActionOfferIn, db: Session = Depends(get_db),
                 user: User = Depends(current_user)):
    o = ActionOffer(request_id=rid, user_id=user.id,
                    message=body.message.strip(), price=body.price)
    db.add(o)
    db.commit()
    db.refresh(o)
    return {"id": o.id}


@router.post("/offers/{oid}/accept")
def accept(oid: int, db: Session = Depends(get_db),
           user: User = Depends(current_user)):
    o = db.query(ActionOffer).filter(ActionOffer.id == oid).first()
    if not o:
        raise HTTPException(404, "Not found")
    r = db.query(ActionRequest).filter(ActionRequest.id == o.request_id).first()
    if not r or r.user_id != user.id:
        raise HTTPException(403, "Only owner can accept")
    o.status = "accepted"
    for other in db.query(ActionOffer).filter(
            ActionOffer.request_id == r.id, ActionOffer.id != oid).all():
        if other.status == "pending":
            other.status = "rejected"
    r.status = "in_progress"
    db.commit()
    return {"ok": True}


@router.post("/offers/{oid}/complete")
def complete(oid: int, db: Session = Depends(get_db),
             user: User = Depends(current_user)):
    o = db.query(ActionOffer).filter(ActionOffer.id == oid).first()
    if not o:
        raise HTTPException(404, "Not found")
    r = db.query(ActionRequest).filter(ActionRequest.id == o.request_id).first()
    if not r or r.user_id != user.id:
        raise HTTPException(403, "Only owner can complete")
    o.status = "completed"
    r.status = "completed"
    db.commit()
    return {"ok": True}
