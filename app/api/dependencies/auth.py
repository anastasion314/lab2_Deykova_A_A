from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.crud.user import user as user_crud
from app.core.security import verify_token

def get_current_user(request: Request, db: Session = Depends(get_db)):
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    
    token = auth_header.split(" ")[1]
    payload = verify_token(token)
    user_id = payload.get("user_id")
    
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )
    
    user = user_crud.get(db, user_id)  # ??????????: user_crud.get() ?????? user_crud.user.get()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    
    return user

def get_current_active_user(current_user = Depends(get_current_user)):
    return current_user

def get_news_owner(news_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    from app.crud.news import news as news_crud
    news = news_crud.get(db, news_id)
    if not news:
        raise HTTPException(status_code=404, detail="News not found")
    
    if not current_user.can_edit_news(news.author_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )
    
    return news

def get_comment_owner(comment_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    from app.crud.comment import comment as comment_crud
    comment = comment_crud.get(db, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    
    if not current_user.can_edit_comment(comment.author_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )
    
    return comment

def require_verified_author(current_user = Depends(get_current_user)):
    if not current_user.can_create_news():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not verified author",
        )
    return current_user

def require_admin(current_user = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required",
        )
    return current_user
