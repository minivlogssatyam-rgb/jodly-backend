from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Post, Comment, Like, User
from ..schemas import PostIn, CommentIn
from ..auth import current_user

router = APIRouter(prefix="/posts", tags=["posts"])


@router.get("")
def feed(limit: int = Query(50, le=200), db: Session = Depends(get_db),
         user: User = Depends(current_user)):
             rows = db.query(Post).order_by(Post.created_at.desc()).limit(limit).all()
                 out = []
                     for p in rows:
                             author = db.query(User).filter(User.id == p.user_id).first()
                                     out.append({
                                                 "id": p.id, "user_id": p.user_id, "content": p.content,
                                                             "image_url": p.image_url, "like_count": p.like_count,
                                                                         "comment_count": p.comment_count, "created_at": p.created_at.isoformat(),
                                                                                     "author_name": author.full_name if author else "User",
                                                                                                 "author_username": author.username if author else "",
                                                                                                         })
                                                                                                             return out


                                                                                                             @router.post("")
                                                                                                             def create(body: PostIn, db: Session = Depends(get_db),
                                                                                                                        user: User = Depends(current_user)):
                                                                                                                            p = Post(user_id=user.id, content=body.content.strip(), image_url=body.image_url)
                                                                                                                                db.add(p); db.commit(); db.refresh(p)
                                                                                                                                    return {"id": p.id, "created_at": p.created_at.isoformat()}


                                                                                                                                    @router.post("/{post_id}/like")
                                                                                                                                    def toggle_like(post_id: int, db: Session = Depends(get_db),
                                                                                                                                                    user: User = Depends(current_user)):
                                                                                                                                                        p = db.query(Post).filter(Post.id == post_id).first()
                                                                                                                                                            if not p:
                                                                                                                                                                    raise HTTPException(404, "Post not found")
                                                                                                                                                                        existing = db.query(Like).filter(
                                                                                                                                                                                Like.post_id == post_id, Like.user_id == user.id).first()
                                                                                                                                                                                    if existing:
                                                                                                                                                                                            db.delete(existing)
                                                                                                                                                                                                    p.like_count = max(0, p.like_count - 1)
                                                                                                                                                                                                            db.commit()
                                                                                                                                                                                                                    return {"liked": False, "count": p.like_count}
                                                                                                                                                                                                                        db.add(Like(post_id=post_id, user_id=user.id))
                                                                                                                                                                                                                            p.like_count += 1
                                                                                                                                                                                                                                db.commit()
                                                                                                                                                                                                                                    return {"liked": True, "count": p.like_count}


                                                                                                                                                                                                                                    @router.get("/{post_id}/comments")
                                                                                                                                                                                                                                    def comments(post_id: int, db: Session = Depends(get_db),
                                                                                                                                                                                                                                                 _: User = Depends(current_user)):
                                                                                                                                                                                                                                                     rows = db.query(Comment).filter(Comment.post_id == post_id).order_by(
                                                                                                                                                                                                                                                             Comment.created_at.asc()).all()
                                                                                                                                                                                                                                                                 out = []
                                                                                                                                                                                                                                                                     for c in rows:
                                                                                                                                                                                                                                                                             author = db.query(User).filter(User.id == c.user_id).first()
                                                                                                                                                                                                                                                                                     out.append({"id": c.id, "content": c.content,
                                                                                                                                                                                                                                                                                                         "author_name": author.full_name if author else "User",
                                                                                                                                                                                                                                                                                                                             "created_at": c.created_at.isoformat()})
                                                                                                                                                                                                                                                                                                                                 return out


                                                                                                                                                                                                                                                                                                                                 @router.post("/{post_id}/comments")
                                                                                                                                                                                                                                                                                                                                 def add_comment(post_id: int, body: CommentIn, db: Session = Depends(get_db),
                                                                                                                                                                                                                                                                                                                                                 user: User = Depends(current_user)):
                                                                                                                                                                                                                                                                                                                                                     p = db.query(Post).filter(Post.id == post_id).first()
                                                                                                                                                                                                                                                                                                                                                         if not p:
                                                                                                                                                                                                                                                                                                                                                                 raise HTTPException(404, "Post not found")
                                                                                                                                                                                                                                                                                                                                                                     c = Comment(post_id=post_id, user_id=user.id, content=body.content.strip())
                                                                                                                                                                                                                                                                                                                                                                         db.add(c); p.comment_count += 1
                                                                                                                                                                                                                                                                                                                                                                             db.commit(); db.refresh(c)
                                                                                                                                                                                                                                                                                                                                                                                 return {"id": c.id, "created_at": c.created_at.isoformat()}