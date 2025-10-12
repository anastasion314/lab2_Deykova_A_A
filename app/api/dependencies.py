from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.crud import user as user_crud
from app.models.user import User

def get_verified_author(author_id: int, db: Session = Depends(get_db)) -> User:
    author = user_crud.user.get(db, author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    if not author.is_verified_author:
        raise HTTPException(status_code=403, detail="Author is not verified")
    return author