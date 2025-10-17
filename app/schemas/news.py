from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime
from .user import User

class NewsBase(BaseModel):
    title: str
    content: str
    cover_image: Optional[str] = None

class NewsCreate(NewsBase):
    author_id: Optional[int] = None  # Будет устанавливаться автоматически

class NewsUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    cover_image: Optional[str] = None

class NewsInDB(NewsBase):
    id: int
    author_id: int
    publication_date: datetime

    model_config = ConfigDict(from_attributes=True)

class News(NewsInDB):
    pass

class NewsWithAuthor(News):
    author: Optional[User] = None

class NewsWithComments(NewsWithAuthor):
    comments_count: Optional[int] = 0

class NewsDetail(NewsWithAuthor):
    comments: list = []  # Будет заполняться комментариями