from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    name: str
    email: str
    avatar_url: Optional[str] = None

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: int
    registration_date: datetime
    is_verified: bool = False

class NewsBase(BaseModel):
    title: str
    content: str
    author_id: int
    cover_image: Optional[str] = None

class NewsCreate(NewsBase):
    pass

class NewsUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    cover_image: Optional[str] = None

class News(NewsBase):
    id: int
    publication_date: datetime

class CommentBase(BaseModel):
    text: str
    news_id: int
    author_id: int

class CommentCreate(CommentBase):
    pass

class CommentUpdate(BaseModel):
    text: Optional[str] = None

class Comment(CommentBase):
    id: int
    publication_date: datetime