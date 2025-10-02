from fastapi import APIRouter, HTTPException
from .schemas import User, UserCreate, News, NewsCreate, Comment, CommentCreate, NewsUpdate, CommentUpdate
from datetime import datetime
from typing import List

router = APIRouter()

# Храним данные в памяти (вместо базы данных)
users_db = []
news_db = []
comments_db = []

# Счетчики для ID
user_id_counter = 1
news_id_counter = 1
comment_id_counter = 1

# === ПОЛЬЗОВАТЕЛИ ===
@router.post("/users/", response_model=User)
def create_user(user: UserCreate):
    global user_id_counter
    
    # Проверяем email на уникальность
    for existing_user in users_db:
        if existing_user.email == user.email:
            raise HTTPException(status_code=400, detail="Email already registered")
    
    new_user = User(
        id=user_id_counter,
        registration_date=datetime.now(),
        is_verified=False,
        **user.dict()
    )
    users_db.append(new_user)
    user_id_counter += 1
    return new_user

@router.get("/users/{user_id}", response_model=User)
def read_user(user_id: int):
    for user in users_db:
        if user.id == user_id:
            return user
    raise HTTPException(status_code=404, detail="User not found")

@router.get("/users/", response_model=List[User])
def read_users():
    return users_db

# Функция для верификации пользователя
@router.post("/users/{user_id}/verify")
def verify_user(user_id: int):
    for user in users_db:
        if user.id == user_id:
            user.is_verified = True
            return {"message": f"User {user.name} is now verified"}
    raise HTTPException(status_code=404, detail="User not found")

# === НОВОСТИ ===
@router.post("/news/", response_model=News)
def create_news(news: NewsCreate):
    global news_id_counter
    
    # Ищем автора
    author = None
    for user in users_db:
        if user.id == news.author_id:
            author = user
            break
    
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    
    if not author.is_verified:
        raise HTTPException(status_code=400, detail="Author is not verified")
    
    new_news = News(
        id=news_id_counter,
        publication_date=datetime.now(),
        **news.dict()
    )
    news_db.append(new_news)
    news_id_counter += 1
    return new_news

@router.get("/news/", response_model=List[News])
def read_news():
    return news_db

@router.get("/news/{news_id}", response_model=News)
def read_news_item(news_id: int):
    for news in news_db:
        if news.id == news_id:
            return news
    raise HTTPException(status_code=404, detail="News not found")

# Обновление новости
@router.put("/news/{news_id}", response_model=News)
def update_news(news_id: int, news_update: NewsUpdate):
    for news in news_db:
        if news.id == news_id:
            # Обновляем только переданные поля
            if news_update.title is not None:
                news.title = news_update.title
            if news_update.content is not None:
                news.content = news_update.content
            if news_update.cover_image is not None:
                news.cover_image = news_update.cover_image
            return news
    raise HTTPException(status_code=404, detail="News not found")

# === КОММЕНТАРИИ ===
@router.post("/comments/", response_model=Comment)
def create_comment(comment: CommentCreate):
    global comment_id_counter
    
    # Проверяем существование новости и автора
    news_exists = any(news.id == comment.news_id for news in news_db)
    author_exists = any(user.id == comment.author_id for user in users_db)
    
    if not news_exists:
        raise HTTPException(status_code=404, detail="News not found")
    if not author_exists:
        raise HTTPException(status_code=404, detail="Author not found")
    
    new_comment = Comment(
        id=comment_id_counter,
        publication_date=datetime.now(),
        **comment.dict()
    )
    comments_db.append(new_comment)
    comment_id_counter += 1
    return new_comment

@router.get("/comments/", response_model=List[Comment])
def read_comments():
    return comments_db

@router.get("/news/{news_id}/comments/", response_model=List[Comment])
def read_news_comments(news_id: int):
    return [comment for comment in comments_db if comment.news_id == news_id]

# Обновление комментария
@router.put("/comments/{comment_id}", response_model=Comment)
def update_comment(comment_id: int, comment_update: CommentUpdate):
    for comment in comments_db:
        if comment.id == comment_id:
            if comment_update.text is not None:
                comment.text = comment_update.text
            return comment
    raise HTTPException(status_code=404, detail="Comment not found")

# Удаление новости с комментариями
@router.delete("/news/{news_id}")
def delete_news(news_id: int):
    global news_db, comments_db
    
    # Ищем новость
    news_to_delete = None
    for news in news_db:
        if news.id == news_id:
            news_to_delete = news
            break
    
    if not news_to_delete:
        raise HTTPException(status_code=404, detail="News not found")
    
    # Удаляем новость
    news_db = [news for news in news_db if news.id != news_id]
    
    # Удаляем все комментарии к этой новости
    comments_db = [comment for comment in comments_db if comment.news_id != news_id]
    
    return {"message": f"News {news_id} and all its comments deleted"}