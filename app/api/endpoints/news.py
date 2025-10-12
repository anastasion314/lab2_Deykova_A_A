from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.schemas.news import News, NewsCreate, NewsUpdate
from app.crud import news as news_crud
from app.api.dependencies import get_verified_author

router = APIRouter()

@router.post("/", response_model=News)
def create_news(news_in: NewsCreate, db: Session = Depends(get_db)):
    # Проверяем, что автор верифицирован
    author = get_verified_author(news_in.author_id, db)
    return news_crud.news.create(db, obj_in=news_in)

@router.get("/", response_model=List[News])
def read_news(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    news_list = news_crud.news.get_multi(db, skip=skip, limit=limit)
    return news_list

@router.get("/{news_id}", response_model=News)
def read_news(news_id: int, db: Session = Depends(get_db)):
    news = news_crud.news.get(db, news_id)
    if not news:
        raise HTTPException(status_code=404, detail="News not found")
    return news

@router.put("/{news_id}", response_model=News)
def update_news(news_id: int, news_in: NewsUpdate, db: Session = Depends(get_db)):
    news = news_crud.news.get(db, news_id)
    if not news:
        raise HTTPException(status_code=404, detail="News not found")
    return news_crud.news.update(db, db_obj=news, obj_in=news_in.dict(exclude_unset=True))

@router.delete("/{news_id}")
def delete_news(news_id: int, db: Session = Depends(get_db)):
    news = news_crud.news.get(db, news_id)
    if not news:
        raise HTTPException(status_code=404, detail="News not found")
    news_crud.news.remove(db, id=news_id)
    return {"message": "News and all associated comments deleted successfully"}