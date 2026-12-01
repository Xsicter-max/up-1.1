from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.dependencies import get_current_user
from app.users.models import User
from app.users.schemas import UserRegisterRequest, UserResponse, UserUpdate
from app.users.service import register_user, update_username

router = APIRouter(prefix="/api/users", tags=["users"])
@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    try: user = register_user(db, payload)
    except ValueError as e:
        if str(e) == "username_taken": raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")
        raise
    return user
@router.get("/me", response_model=UserResponse)
def read_me(current_user: User = Depends(get_current_user)): return current_user
@router.patch("/me", response_model=UserResponse)
def update_me(payload: UserUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try: user = update_username(db, current_user, payload.username)
    except ValueError as e:
        if str(e) == "username_taken": raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")
        raise
    return user
