from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.crud.user import user as user_crud
from app.crud.session import refresh_session
from app.schemas.auth import (
    Token, LoginRequest, RegisterRequest, 
    RefreshTokenRequest, SessionInfo
)
from app.core.security import (
    verify_password, get_password_hash,
    create_access_token, create_refresh_token
)
from app.api.dependencies.auth import get_current_user
from datetime import timedelta
from app.core.config import settings

router = APIRouter()

@router.post("/register", response_model=Token)
def register(user_data: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    existing_user = user_crud.get_by_email(db, email=user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    
    user_in = {
        "name": user_data.name,
        "email": user_data.email,
        "hashed_password": get_password_hash(user_data.password),
        "is_admin": user_data.email in settings.ADMIN_EMAILS
    }
    
    user = user_crud.create(db, obj_in=user_in)
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"user_id": user.id, "email": user.email},
        expires_delta=access_token_expires
    )
    
    refresh_token = create_refresh_token({"user_id": user.id})
    user_agent = request.headers.get("user-agent", "")
    
    # ?????????? refresh_session ????????
    refresh_session.create(
        db,
        obj_in={
            "user_id": user.id,
            "refresh_token": refresh_token,
            "user_agent": user_agent
        }
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@router.post("/login", response_model=Token)
def login(login_data: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = user_crud.get_by_email(db, login_data.email)
    if not user or not user.hashed_password or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"user_id": user.id, "email": user.email},
        expires_delta=access_token_expires
    )
    
    refresh_token = create_refresh_token({"user_id": user.id})
    user_agent = request.headers.get("user-agent", "")
    
    refresh_session.create(
        db,
        obj_in={
            "user_id": user.id,
            "refresh_token": refresh_token,
            "user_agent": user_agent
        }
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@router.post("/refresh", response_model=Token)
def refresh_token(refresh_data: RefreshTokenRequest, request: Request, db: Session = Depends(get_db)):
    from app.core.security import verify_token
    
    payload = verify_token(refresh_data.refresh_token)
    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token type",
        )
    
    session = refresh_session.get_by_token(db, refresh_data.refresh_token)
    if not session or not session.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )
    
    user = user_crud.get(db, session.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"user_id": user.id, "email": user.email},
        expires_delta=access_token_expires
    )
    
    new_refresh_token = create_refresh_token({"user_id": user.id})
    user_agent = request.headers.get("user-agent", "")
    
    refresh_session.update(
        db,
        db_obj=session,
        obj_in={"refresh_token": new_refresh_token, "user_agent": user_agent}
    )
    
    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }

@router.post("/logout")
def logout(refresh_data: RefreshTokenRequest, db: Session = Depends(get_db)):
    session = refresh_session.get_by_token(db, refresh_data.refresh_token)
    if session:
        refresh_session.deactivate(db, session.id)
    
    return {"message": "Successfully logged out"}

@router.get("/sessions", response_model=list[SessionInfo])
def get_my_sessions(current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = refresh_session.get_active_by_user(db, current_user.id)
    return sessions
