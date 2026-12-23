from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Listing, User
from ..schemas import ListingIn
from ..auth import current_user

router = APIRouter(prefix="/market", tags=["market"])


@router.get("/listings")
def browse(db: Session = Depends(get_db), _: User = Depends(current_user)):
    rows = db.query(Listing).order_by(Listing.created_at.desc()).limit(200).all()
        out = []
            for l in rows:
                    seller = db.query(User).filter(User.id == l.user_id).first()
                            out.append({"id": l.id, "user_id": l.user_id, "title": l.title,
                                                "description": l.description or "", "category": l.category,
                                                                    "price": l.price,
                                                                                        "seller_name": seller.full_name if seller else "User"})
                                                                                            return out


                                                                                            @router.post("/listings")
                                                                                            def add(body: ListingIn, db: Session = Depends(get_db),
                                                                                                    user: User = Depends(current_user)):
                                                                                                        l = Listing(user_id=user.id, title=body.title.strip(),
                                                                                                                        description=body.description, category=body.category,
                                                                                                                                        price=body.price)
                                                                                                                                            db.add(l); db.commit(); db.refresh(l)
                                                                                                                                                return {"id": l.id}