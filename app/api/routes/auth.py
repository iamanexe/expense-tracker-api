from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.models.entities import User
from app.schemas.common import Token, UserCreate, UserOut
from app.services.auth_service import login, register

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register_user(data: UserCreate, db: Session = Depends(get_db)):
    return register(db, data)


@router.post("/login", response_model=Token)
def login_user(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    return {"access_token": login(db, form.username, form.password)}


@router.get("/me", response_model=UserOut)
def current_user(user: User = Depends(get_current_user)):
    return user

