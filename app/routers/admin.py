from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import get_db
from ..models import (User, Post, Report, PayoutRequest, Notification,
                      WalletTransaction, AuditLog, Business, Listing)
from ..auth import current_admin

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/stats")
def stats(db: Session = Depends(get_db), _: User = Depends(current_admin)):
    return {
        "users": db.query(func.count(User.id)).scalar(),
        "posts": db.query(func.count(Post.id)).scalar(),
        "pending_reports": db.query(func.count(Report.id)).filter(Report.status == "pending").scalar(),
        "pending_payouts": db.query(func.count(PayoutRequest.id)).filter(PayoutRequest.status == "pending").scalar(),
        "businesses": db.query(func.count(Business.id)).scalar(),
        "listings": db.query(func.count(Listing.id)).scalar(),
    }

@router.get("/users")
def list_users(db: Session = Depends(get_db), _: User = Depends(current_admin)):
    rows = db.query(User).order_by(User.created_at.desc()).limit(200).all()
    return [{"id": u.id, "full_name": u.full_name, "username": u.username,
             "email": u.email, "xp": u.xp, "level": u.level,
             "is_active": u.is_active, "is_admin": u.is_admin,
             "is_verified": getattr(u, "is_verified", False)} for u in rows]

@router.post("/users/{user_id}/verify")
def verify_user(user_id: int, db: Session = Depends(get_db),
                admin: User = Depends(current_admin)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(404, "User not found")
    u.is_verified = True
    db.add(AuditLog(actor_id=admin.id, action="verify_user", target=str(user_id)))
    db.add(Notification(user_id=u.id, title="Profile verified",
                        body="Aapka JODLY profile verify ho gaya hai.", type="account"))
    db.commit()
    return {"ok": True}

@router.post("/users/{user_id}/ban")
def ban_user(user_id: int, body: dict, db: Session = Depends(get_db),
             admin: User = Depends(current_admin)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(404, "User not found")
    active = bool(body.get("active", False))
    u.is_active = active
    reason = body.get("reason", "")
    db.add(AuditLog(actor_id=admin.id, action="set_user_active",
                    target=str(user_id), detail=reason))
    db.commit()
    return {"ok": True, "is_active": active}

@router.get("/reports")
def list_reports(db: Session = Depends(get_db), _: User = Depends(current_admin)):
    rows = db.query(Report).order_by(Report.created_at.desc()).limit(200).all()
    return [{"id": r.id, "reporter_id": r.reporter_id,
             "target_type": r.target_type, "target_id": r.target_id,
             "reason": r.reason, "status": r.status,
             "created_at": r.created_at.isoformat()} for r in rows]

@router.post("/reports/{report_id}/status")
def update_report(report_id: int, body: dict, db: Session = Depends(get_db),
                  admin: User = Depends(current_admin)):
    r = db.query(Report).filter(Report.id == report_id).first()
    if not r:
        raise HTTPException(404, "Report not found")
    r.status = body.get("status", "reviewed")
    db.add(AuditLog(actor_id=admin.id, action="report_status",
                    target=str(report_id), detail=r.status))
    db.commit()
    return {"ok": True, "status": r.status}

@router.get("/payouts")
def list_payouts(db: Session = Depends(get_db), _: User = Depends(current_admin)):
    rows = db.query(PayoutRequest).order_by(PayoutRequest.created_at.desc()).limit(200).all()
    return [{"id": r.id, "user_id": r.user_id, "amount": r.amount,
             "upi_id": r.upi_id, "phone": r.phone, "status": r.status,
             "admin_note": r.admin_note, "created_at": r.created_at.isoformat()} for r in rows]

@router.post("/payouts/{payout_id}/process")
def process_payout(payout_id: int, body: dict, db: Session = Depends(get_db),
                   admin: User = Depends(current_admin)):
    pr = db.query(PayoutRequest).filter(PayoutRequest.id == payout_id).first()
    if not pr:
        raise HTTPException(404, "Payout request not found")
    status = body.get("status", "paid")
    note = body.get("admin_note", "")
    if status not in ("approved", "paid", "rejected"):
        raise HTTPException(400, "Invalid status")
    pr.status = status
    pr.admin_note = note
    pr.processed_at = datetime.now(timezone.utc)
    if status == "paid":
        db.add(WalletTransaction(user_id=pr.user_id, amount=-pr.amount,
                                 type="payout", status="completed",
                                 note=f"Paid to UPI {pr.upi_id}"))
        db.add(Notification(user_id=pr.user_id, title="Payment sent",
                            body=f"Aapko ₹{pr.amount} bhej diye gaye hain. UPI account check karein.",
                            type="payout"))
    elif status == "rejected":
        db.add(Notification(user_id=pr.user_id, title="Payout rejected",
                            body=f"Payout request rejected: {note or 'Please check details.'}",
                            type="payout"))
    db.add(AuditLog(actor_id=admin.id, action="process_payout",
                    target=str(payout_id), detail=f"{status}: {note}"))
    db.commit()
    return {"ok": True, "status": status}

@router.post("/notifications/broadcast")
def broadcast(body: dict, db: Session = Depends(get_db),
              admin: User = Depends(current_admin)):
    title = (body.get("title") or "").strip()
    msg = (body.get("body") or "").strip()
    if not title or not msg:
        raise HTTPException(400, "title and body required")
    users = db.query(User).filter(User.is_active == True).all()
    for u in users:
        db.add(Notification(user_id=u.id, title=title, body=msg, type="broadcast"))
    db.add(AuditLog(actor_id=admin.id, action="broadcast", target="all_users", detail=title))
    db.commit()
    return {"ok": True, "sent": len(users)}

@router.get("/audit-logs")
def audit_logs(db: Session = Depends(get_db), _: User = Depends(current_admin)):
    rows = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(200).all()
    return [{"id": r.id, "actor_id": r.actor_id, "action": r.action,
             "target": r.target, "detail": r.detail,
             "created_at": r.created_at.isoformat()} for r in rows]
