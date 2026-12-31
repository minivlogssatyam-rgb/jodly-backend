import re
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Report, UserBlock, Notification, AuditLog
from ..auth import current_user

router = APIRouter(tags=["moderation"])

SCAM_WORDS = [
    "otp", "password", "upi pin", "cvv", "click link", "free money",
    "lottery", "prize money", "advance payment", "pay first", "registration fee"
]
ABUSE_WORDS = [
    "sex", "porn", "nude", "xxx", "rape", "fuck", "bitch", "randi", "gaali"
]

def rule_check(text_in: str):
    t = (text_in or "").lower()
    score = 0
    reasons = []
    for w in SCAM_WORDS:
        if w in t:
            score += 40
            reasons.append(f"possible scam keyword: {w}")
    for w in ABUSE_WORDS:
        if w in t:
            score += 50
            reasons.append(f"abusive/sexual keyword: {w}")
    if re.search(r"\b\d{10}\b", t) and ("otp" in t or "call" in t):
        score += 20
        reasons.append("phone number + suspicious context")
    flagged = score >= 40
    return {"flagged": flagged, "risk_score": min(score, 100), "reasons": reasons}

@router.post("/moderation/check")
def check(body: dict, _: User = Depends(current_user)):
    return rule_check(body.get("text", ""))

@router.post("/reports")
def create_report(body: dict, db: Session = Depends(get_db),
                  user: User = Depends(current_user)):
    target_type = body.get("target_type", "").strip()
    target_id = int(body.get("target_id", 0))
    reason = body.get("reason", "").strip()
    if not target_type or target_id <= 0 or not reason:
        raise HTTPException(400, "target_type, target_id and reason required")
    r = Report(reporter_id=user.id, target_type=target_type,
               target_id=target_id, reason=reason)
    db.add(r)
    db.add(AuditLog(actor_id=user.id, action="report_created",
                    target=f"{target_type}:{target_id}", detail=reason))
    db.commit()
    return {"id": r.id, "status": "pending"}

@router.get("/reports/my")
def my_reports(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = db.query(Report).filter(Report.reporter_id == user.id).order_by(
        Report.created_at.desc()).limit(50).all()
    return [{"id": x.id, "target_type": x.target_type, "target_id": x.target_id,
             "reason": x.reason, "status": x.status} for x in rows]

@router.post("/blocks")
def block_user(body: dict, db: Session = Depends(get_db),
               user: User = Depends(current_user)):
    blocked_id = int(body.get("blocked_id", 0))
    if blocked_id <= 0 or blocked_id == user.id:
        raise HTTPException(400, "invalid user id")
    exists = db.query(UserBlock).filter(
        UserBlock.blocker_id == user.id,
        UserBlock.blocked_id == blocked_id).first()
    if not exists:
        db.add(UserBlock(blocker_id=user.id, blocked_id=blocked_id))
        db.commit()
    return {"blocked": True}

@router.delete("/blocks/{blocked_id}")
def unblock_user(blocked_id: int, db: Session = Depends(get_db),
                 user: User = Depends(current_user)):
    db.query(UserBlock).filter(
        UserBlock.blocker_id == user.id,
        UserBlock.blocked_id == blocked_id).delete()
    db.commit()
    return {"blocked": False}

@router.get("/blocks")
def list_blocks(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = db.query(UserBlock).filter(UserBlock.blocker_id == user.id).all()
    return [{"blocked_id": r.blocked_id} for r in rows]
