from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.schemas import LoginRequest, TokenResponse
from app.auth.service import authenticate_user, create_session, delete_session, TOKEN_TTL_SECONDS
from app.auth.dependencies import get_current_user
from app.users.models import User

router = APIRouter(prefix="/api/auth", tags=["auth"])
@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = authenticate_user(db, payload.username, payload.password)
    if user is None: raise HTTPException(401, detail="Invalid username or password")
    token, _ = create_session(db, user)
    response.set_cookie(key="access_token", value=token, max_age=TOKEN_TTL_SECONDS, httponly=True, samesite="lax", path="/", secure=False)
    return TokenResponse(access_token=token, expires_in=TOKEN_TTL_SECONDS)
@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request, response: Response, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    auth_header = request.headers.get("Authorization")
    token = None
    if auth_header:
        scheme, _, value = auth_header.partition(" ")
        if scheme.lower() == "bearer" and value: token = value
    if token is None: token = request.cookies.get("access_token")
    if token: delete_session(db, token)
    response.delete_cookie(key="access_token", path="/", samesite="lax", httponly=True)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
