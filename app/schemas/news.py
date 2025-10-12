from pydantic import BaseModel
from datetime import datetime
from typing import Any, Optional
from app.schemas.user import User

class NewsBase(BaseModel):
    title: str
    content: dict[str, Any]  # Для JSON формата
    cover_image: Optional[str] = None

class NewsCreate(NewsBase):
    author_id: int

class NewsUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[dict[str, Any]] = None
    cover_image: Optional[str] = None

class News(NewsBase):
    id: int
    author_id: int
    publication_date: datetime
    author: User

    class Config:
        from_attributes = True