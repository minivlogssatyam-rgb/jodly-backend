from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
import os

from .database import Base, engine
from .routers import (auth, users, posts, skills, challenges,
                      action_network, earn, local, creator,
                      market, ai, qr, upload, moderation, wallet, admin)

Base.metadata.create_all(bind=engine)

# Safe column migrations for existing Neon DB
with engine.begin() as conn:
    conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS is_admin BOOLEAN DEFAULT FALSE"))
    conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS is_verified BOOLEAN DEFAULT FALSE"))
    conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS referral_code VARCHAR(30)"))
    conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS referred_by INTEGER"))

app = FastAPI(title="JODLY API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(posts.router)
app.include_router(skills.router)
app.include_router(challenges.router)
app.include_router(action_network.router)
app.include_router(earn.router)
app.include_router(local.router)
app.include_router(creator.router)
app.include_router(market.router)
app.include_router(ai.router)
app.include_router(qr.router)
app.include_router(upload.router)
app.include_router(moderation.router)
app.include_router(wallet.router)
app.include_router(wallet.earn_router)
app.include_router(admin.router)

if os.path.isdir("uploads"):
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.get("/")
def root():
    return {"ok": True, "service": "jodly-api", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy"}
