from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Challenge, ChallengeParticipant, User
from ..schemas import ChallengeIn
from ..auth import current_user

router = APIRouter(prefix="/challenges", tags=["challenges"])


@router.get("")
def browse(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = db.query(Challenge).order_by(Challenge.starts_at.desc()).limit(100).all()
        out = []
            for c in rows:
                    jp = db.query(ChallengeParticipant).filter(
                                ChallengeParticipant.challenge_id == c.id,
                                            ChallengeParticipant.user_id == user.id).first()
                                                    out.append({
                                                                "id": c.id, "title": c.title, "description": c.description or "",
                                                                            "category": c.category, "xp_reward": c.xp_reward,
                                                                                        "starts_at": c.starts_at.isoformat() if c.starts_at else None,
                                                                                                    "ends_at": c.ends_at.isoformat() if c.ends_at else None,
                                                                                                                "joined": jp is not None,
                                                                                                                            "progress": jp.progress if jp else 0,
                                                                                                                                        "completed": jp.completed if jp else False,
                                                                                                                                                })
                                                                                                                                                    return out


                                                                                                                                                    @router.post("")
                                                                                                                                                    def create(body: ChallengeIn, db: Session = Depends(get_db),
                                                                                                                                                               _: User = Depends(current_user)):
                                                                                                                                                                   now = datetime.now(timezone.utc)
                                                                                                                                                                       c = Challenge(title=body.title.strip(), description=body.description,
                                                                                                                                                                                         category=body.category, xp_reward=body.xp_reward,
                                                                                                                                                                                                           starts_at=now, ends_at=now + timedelta(days=body.days))
                                                                                                                                                                                                               db.add(c); db.commit(); db.refresh(c)
                                                                                                                                                                                                                   return {"id": c.id}


                                                                                                                                                                                                                   @router.post("/{cid}/join")
                                                                                                                                                                                                                   def join(cid: int, db: Session = Depends(get_db),
                                                                                                                                                                                                                            user: User = Depends(current_user)):
                                                                                                                                                                                                                                if not db.query(ChallengeParticipant).filter(
                                                                                                                                                                                                                                            ChallengeParticipant.challenge_id == cid,
                                                                                                                                                                                                                                                        ChallengeParticipant.user_id == user.id).first():
                                                                                                                                                                                                                                                                db.add(ChallengeParticipant(challenge_id=cid, user_id=user.id))
                                                                                                                                                                                                                                                                        db.commit()
                                                                                                                                                                                                                                                                            return {"joined": True}


                                                                                                                                                                                                                                                                            @router.post("/{cid}/progress")
                                                                                                                                                                                                                                                                            def progress(cid: int, value: int, db: Session = Depends(get_db),
                                                                                                                                                                                                                                                                                         user: User = Depends(current_user)):
                                                                                                                                                                                                                                                                                             jp = db.query(ChallengeParticipant).filter(
                                                                                                                                                                                                                                                                                                     ChallengeParticipant.challenge_id == cid,
                                                                                                                                                                                                                                                                                                             ChallengeParticipant.user_id == user.id).first()
                                                                                                                                                                                                                                                                                                                 if not jp:
                                                                                                                                                                                                                                                                                                                         return {"ok": False}
                                                                                                                                                                                                                                                                                                                             jp.progress = max(0, min(100, value))
                                                                                                                                                                                                                                                                                                                                 jp.completed = jp.progress >= 100
                                                                                                                                                                                                                                                                                                                                     if jp.completed:
                                                                                                                                                                                                                                                                                                                                             u = db.query(User).filter(User.id == user.id).first()
                                                                                                                                                                                                                                                                                                                                                     ch = db.query(Challenge).filter(Challenge.id == cid).first()
                                                                                                                                                                                                                                                                                                                                                             if u and ch:
                                                                                                                                                                                                                                                                                                                                                                         u.xp += ch.xp_reward
                                                                                                                                                                                                                                                                                                                                                                                     u.level = max(1, u.xp // 100 + 1)
                                                                                                                                                                                                                                                                                                                                                                                         db.commit()
                                                                                                                                                                                                                                                                                                                                                                                             return {"progress": jp.progress, "completed": jp.completed}