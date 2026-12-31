from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import get_db
from ..models import (User, WalletTransaction, PayoutRequest, Task,
                      TaskSubmission, Referral, Notification, AuditLog)
from ..auth import current_user

router = APIRouter(prefix="/wallet", tags=["wallet"])
earn_router = APIRouter(prefix="/earn", tags=["earn"])

def ensure_referral_code(user: User):
    if not getattr(user, "referral_code", None):
        return f"JODLY{user.id:04d}"
    return user.referral_code

@router.get("/balance")
def balance(db: Session = Depends(get_db), user: User = Depends(current_user)):
    earned = db.query(func.coalesce(func.sum(WalletTransaction.amount), 0)).filter(
        WalletTransaction.user_id == user.id,
        WalletTransaction.amount > 0,
        WalletTransaction.status == "completed").scalar() or 0
    paid_out = db.query(func.coalesce(func.sum(PayoutRequest.amount), 0)).filter(
        PayoutRequest.user_id == user.id,
        PayoutRequest.status.in_(["pending", "approved", "paid"])).scalar() or 0
    return {"points_balance": int(earned) - int(paid_out),
            "total_earned": int(earned), "payout_reserved_or_paid": int(paid_out),
            "referral_code": ensure_referral_code(user)}

@router.get("/transactions")
def transactions(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = db.query(WalletTransaction).filter(
        WalletTransaction.user_id == user.id).order_by(
        WalletTransaction.created_at.desc()).limit(100).all()
    return [{"id": r.id, "amount": r.amount, "type": r.type,
             "status": r.status, "note": r.note,
             "created_at": r.created_at.isoformat()} for r in rows]

@router.post("/withdraw")
def withdraw(body: dict, db: Session = Depends(get_db),
             user: User = Depends(current_user)):
    amount = int(body.get("amount", 0))
    upi_id = (body.get("upi_id") or "").strip()
    phone = (body.get("phone") or "").strip()
    if amount < 100:
        raise HTTPException(400, "Minimum payout request is 100 points")
    if not upi_id:
        raise HTTPException(400, "UPI ID required")
    earned = db.query(func.coalesce(func.sum(WalletTransaction.amount), 0)).filter(
        WalletTransaction.user_id == user.id,
        WalletTransaction.amount > 0,
        WalletTransaction.status == "completed").scalar() or 0
    reserved = db.query(func.coalesce(func.sum(PayoutRequest.amount), 0)).filter(
        PayoutRequest.user_id == user.id,
        PayoutRequest.status.in_(["pending", "approved", "paid"])).scalar() or 0
    available = int(earned) - int(reserved)
    if amount > available:
        raise HTTPException(400, f"Insufficient balance. Available: {available}")
    pr = PayoutRequest(user_id=user.id, amount=amount, upi_id=upi_id, phone=phone)
    db.add(pr)
    db.add(AuditLog(actor_id=user.id, action="payout_requested",
                    target=f"payout:{amount}", detail=upi_id))
    db.commit()
    db.refresh(pr)
    return {"payout_request_id": pr.id, "status": pr.status}

@router.get("/payouts")
def my_payouts(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = db.query(PayoutRequest).filter(
        PayoutRequest.user_id == user.id).order_by(
        PayoutRequest.created_at.desc()).all()
    return [{"id": r.id, "amount": r.amount, "upi_id": r.upi_id,
             "status": r.status, "admin_note": r.admin_note,
             "created_at": r.created_at.isoformat()} for r in rows]

@earn_router.get("/tasks")
def list_tasks(db: Session = Depends(get_db), _: User = Depends(current_user)):
    rows = db.query(Task).filter(Task.active == True).order_by(Task.id.desc()).limit(50).all()
    return [{"id": t.id, "title": t.title, "description": t.description,
             "reward_points": t.reward_points} for t in rows]

@earn_router.post("/tasks/{task_id}/submit")
def submit_task(task_id: int, body: dict, db: Session = Depends(get_db),
                user: User = Depends(current_user)):
    t = db.query(Task).filter(Task.id == task_id, Task.active == True).first()
    if not t:
        raise HTTPException(404, "Task not found")
    s = TaskSubmission(task_id=task_id, user_id=user.id,
                       proof_text=(body.get("proof_text") or "")[:1000])
    db.add(s)
    db.add(Notification(user_id=user.id, title="Task submitted",
                        body=f"Your submission for '{t.title}' is under review.",
                        type="task"))
    db.commit()
    db.refresh(s)
    return {"submission_id": s.id, "status": "pending"}

@earn_router.post("/referral/apply")
def apply_referral(body: dict, db: Session = Depends(get_db),
                   user: User = Depends(current_user)):
    code = (body.get("referral_code") or "").strip().upper()
    if not code:
        raise HTTPException(400, "Referral code required")
    if getattr(user, "referred_by", None):
        raise HTTPException(400, "Referral already applied")
    referrer = db.query(User).filter(User.referral_code == code).first()
    if not referrer or referrer.id == user.id:
        raise HTTPException(400, "Invalid referral code")
    user.referred_by = referrer.id
    db.add(Referral(referrer_id=referrer.id, referred_id=user.id,
                    code_used=code, reward_points=0, status="pending"))
    db.commit()
    return {"ok": True, "status": "pending", "message": "Referral recorded. Reward after verification."}
