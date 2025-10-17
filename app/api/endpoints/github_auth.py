from fastapi import APIRouter, Depends, Request
from fastapi_sso.sso.github import GithubSSO
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.core.config import settings
from app.crud import user as user_crud, session as session_crud
from app.core.security import create_access_token, create_refresh_token
from app.schemas.auth import Token
from datetime import timedelta

router = APIRouter()

github_sso = GithubSSO(
    client_id=settings.GITHUB_CLIENT_ID,
    client_secret=settings.GITHUB_CLIENT_SECRET,
    redirect_uri="http://localhost:8000/auth/github/callback"
)

@router.get("/login")
async def github_login():
    with github_sso:
        return await github_sso.get_login_redirect()

@router.get("/callback", response_model=Token)
async def github_callback(request: Request, db: Session = Depends(get_db)):
    with github_sso:
        user_info = await github_sso.verify_and_process(request)
    
    if not user_info:
        return {"error": "Authentication failed"}
    
    # Ищем или создаем пользователя
    user = user_crud.user.get_by_email(db, user_info.email)
    if not user:
        user_in = {
            "name": user_info.display_name or user_info.email.split('@')[0],
            "email": user_info.email,
            "avatar_url": user_info.picture,
            "is_admin": user_info.email in settings.ADMIN_EMAILS
        }
        user = user_crud.user.create(db, obj_in=user_in)
    
    # Создаем токены
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"user_id": user.id, "email": user.email},
        expires_delta=access_token_expires
    )
    
    refresh_token = create_refresh_token()
    user_agent = request.headers.get("user-agent", "")
    
    # Сохраняем сессию
    session_crud.refresh_session.create(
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