from datetime import datetime, timezone
import hashlib
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.users.models import User
from app.auth.models import AuthSession

def _hash_token(token: str) -> str: return hashlib.sha256(token.encode("utf-8")).hexdigest()
def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    auth_header = request.headers.get("Authorization")
    token = None
    if auth_header is not None:
        scheme, _, value = auth_header.partition(" ")
        if scheme.lower() != "bearer" or not value: raise HTTPException(401, detail="Invalid header", headers={"WWW-Authenticate": "Bearer"})
        token = value
    else: token = request.cookies.get("access_token")
    if not token: raise HTTPException(401, detail="Not authenticated", headers={"WWW-Authenticate": "Bearer"})
    session = db.query(AuthSession).filter(AuthSession.token_hash == _hash_token(token)).first()
    if session is None: raise HTTPException(401, detail="Invalid token", headers={"WWW-Authenticate": "Bearer"})
    expires_at = session.expires_at
    if expires_at.tzinfo is None: expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < datetime.now(timezone.utc): raise HTTPException(401, detail="Expired", headers={"WWW-Authenticate": "Bearer"})
    user = db.query(User).filter(User.id == session.user_id).first()
    if user is None: raise HTTPException(401, detail="User not found", headers={"WWW-Authenticate": "Bearer"})
    return user
