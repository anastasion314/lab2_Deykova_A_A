from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.schemas.news import News, NewsCreate, NewsUpdate
from app.crud.news import news as news_crud
from app.api.dependencies.auth import (
    get_current_user, require_verified_author, 
    get_news_owner, require_admin
)

router = APIRouter()

@router.post("/", response_model=News)
def create_news(
    news_in: NewsCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_verified_author)
):
    news_data = news_in.dict()
    news_data["author_id"] = current_user.id
    return news_crud.create(db, obj_in=news_data)

@router.get("/", response_model=List[News])
def read_news(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    news_list = news_crud.get_multi(db, skip=skip, limit=limit)
    return news_list

@router.get("/{news_id}", response_model=News)
def read_single_news(news_id: int, db: Session = Depends(get_db)):
    news = news_crud.get(db, news_id)
    if not news:
        raise HTTPException(status_code=404, detail="News not found")
    return news

@router.put("/{news_id}", response_model=News)
def update_news(
    news_id: int,
    news_in: NewsUpdate,
    news = Depends(get_news_owner),
    db: Session = Depends(get_db)
):
    return news_crud.update(
        db, 
        db_obj=news, 
        obj_in=news_in.dict(exclude_unset=True)
    )

@router.delete("/{news_id}")
def delete_news(
    news_id: int,
    news = Depends(get_news_owner),
    db: Session = Depends(get_db)
):
    news_crud.remove(db, id=news_id)
    return {"message": "News and all associated comments deleted successfully"}
