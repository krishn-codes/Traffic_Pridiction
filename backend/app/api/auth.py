from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.schemas.auth import UserCreate, UserLogin, UserOut, Token, UserUpdate
from app.models.user import User
from app.services.auth_service import register_new_user, authenticate_user, get_current_user
from app.utils.security import create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """Registers a new user and issues a JWT token."""
    user = register_new_user(db, user_in)
    access_token = create_access_token(subject=user.id)
    return Token(access_token=access_token, token_type="bearer", user=UserOut.model_validate(user))

@router.post("/login", response_model=Token)
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """Authenticates user credentials and returns JWT bearer token."""
    user = authenticate_user(db, login_data)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(subject=user.id)
    return Token(access_token=access_token, token_type="bearer", user=UserOut.model_validate(user))

@router.get("/me", response_model=UserOut)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """Returns currently authenticated user profile."""
    return UserOut.model_validate(current_user)

@router.put("/profile", response_model=UserOut)
def update_user_profile(update_data: UserUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Updates user profile settings and preferences."""
    if update_data.full_name:
        current_user.full_name = update_data.full_name
    if update_data.preferred_unit:
        current_user.preferred_unit = update_data.preferred_unit
    if update_data.preferred_theme:
        current_user.preferred_theme = update_data.preferred_theme
    if update_data.avatar_url:
        current_user.avatar_url = update_data.avatar_url
    
    db.commit()
    db.refresh(current_user)
    return UserOut.model_validate(current_user)
