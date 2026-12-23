from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .config import JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRES_HOURS
from .database import get_db
from .models import User

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
bearer = HTTPBearer(auto_error=False)


def hash_password(p: str) -> str:
    return pwd.hash(p)


    def verify_password(p: str, h: str) -> bool:
        try:
                return pwd.verify(p, h)
                    except Exception:
                            return False


                            def make_token(user: User) -> str:
                                payload = {
                                        "sub": str(user.id),
                                                "username": user.username,
                                                        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRES_HOURS),
                                                            }
                                                                return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


                                                                def current_user(creds: HTTPAuthorizationCredentials = Depends(bearer),
                                                                                 db: Session = Depends(get_db)) -> User:
                                                                                     if creds is None:
                                                                                             raise HTTPException(status_code=401, detail="Missing token")
                                                                                                 try:
                                                                                                         payload = jwt.decode(creds.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
                                                                                                                 user_id = int(payload.get("sub", "0"))
                                                                                                                     except (JWTError, ValueError):
                                                                                                                             raise HTTPException(status_code=401, detail="Invalid token")
                                                                                                                                 user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
                                                                                                                                     if not user:
                                                                                                                                             raise HTTPException(status_code=401, detail="User not found")
                                                                                                                                                 return user


                                                                                                                                                 def current_admin(user: User = Depends(current_user)) -> User:
                                                                                                                                                     if not user.is_admin:
                                                                                                                                                             raise HTTPException(status_code=403, detail="Admin required")
                                                                                                                                                                 return user