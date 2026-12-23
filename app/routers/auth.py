from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..schemas import RegisterIn, LoginIn, TokenOut, UserOut
from ..auth import hash_password, verify_password, make_token, current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenOut)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == body.username).first():
            raise HTTPException(status_code=400, detail="Username already exists")
                if body.email and db.query(User).filter(User.email == body.email).first():
                        raise HTTPException(status_code=400, detail="Email already registered")

                            u = User(
                                    full_name=body.full_name.strip(),
                                            username=body.username.strip(),
                                                    email=body.email,
                                                            phone=body.phone,
                                                                    password_hash=hash_password(body.password),
                                                                        )
                                                                            db.add(u)
                                                                                db.commit()
                                                                                    db.refresh(u)
                                                                                        return TokenOut(token=make_token(u), user_id=u.id,
                                                                                                            username=u.username, full_name=u.full_name)


                                                                                                            @router.post("/login", response_model=TokenOut)
                                                                                                            def login(body: LoginIn, db: Session = Depends(get_db)):
                                                                                                                u = db.query(User).filter(User.username == body.identifier).first()
                                                                                                                    if not u:
                                                                                                                            u = db.query(User).filter(User.email == body.identifier).first()
                                                                                                                                if not u or not verify_password(body.password, u.password_hash):
                                                                                                                                        raise HTTPException(status_code=401, detail="Invalid credentials")
                                                                                                                                            return TokenOut(token=make_token(u), user_id=u.id,
                                                                                                                                                                username=u.username, full_name=u.full_name)


                                                                                                                                                                @router.get("/me", response_model=UserOut)
                                                                                                                                                                def me(user: User = Depends(current_user)):
                                                                                                                                                                    return user