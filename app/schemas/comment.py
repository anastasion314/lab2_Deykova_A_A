from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.schemas.user import User
from app.schemas.news import News

class CommentBase(BaseModel):
    text: str

class CommentCreate(CommentBase):
    news_id: int
    author_id: int

class CommentUpdate(BaseModel):
    text: Optional[str] = None

class Comment(CommentBase):
    id: int
    news_id: int
    author_id: int
    publication_date: datetime
    author: User
    news: News

    class Config:
        from_attributes = True