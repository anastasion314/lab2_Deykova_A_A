from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime
from .user import User
from .news import News

class CommentBase(BaseModel):
    text: str

class CommentCreate(CommentBase):
    news_id: int
    author_id: Optional[int] = None  # Будет устанавливаться автоматически

class CommentUpdate(BaseModel):
    text: Optional[str] = None

class CommentInDB(CommentBase):
    id: int
    news_id: int
    author_id: int
    publication_date: datetime

    model_config = ConfigDict(from_attributes=True)

class Comment(CommentInDB):
    pass

class CommentWithAuthor(Comment):
    author: Optional[User] = None

class CommentWithNews(CommentWithAuthor):
    news: Optional[News] = None

class CommentDetail(CommentWithNews):
    pass