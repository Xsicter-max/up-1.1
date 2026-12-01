import secrets, hashlib
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from pwdlib import PasswordHash
from app.users.models import User
from app.auth.models import AuthSession

password_hash = PasswordHash.recommended()
TOKEN_TTL_SECONDS = 86400
def _hash_token(token: str) -> str: return hashlib.sha256(token.encode("utf-8")).hexdigest()
def authenticate_user(db: Session, username: str, password: str) -> User | None:
    user = db.query(User).filter(User.username == username).first()
    if user is None or not password_hash.verify(password, user.password_hash): return None
    return user
def create_session(db: Session, user: User) -> tuple[str, AuthSession]:
    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(seconds=TOKEN_TTL_SECONDS)
    session = AuthSession(user_id=user.id, token_hash=_hash_token(token), expires_at=expires_at)
    db.add(session); db.commit(); db.refresh(session); return token, session
def delete_session(db: Session, token: str) -> bool:
    session = db.query(AuthSession).filter(AuthSession.token_hash == _hash_token(token)).first()
    if session is None: return False
    db.delete(session); db.commit(); return True
