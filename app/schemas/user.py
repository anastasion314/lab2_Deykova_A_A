from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    name: str
    email: EmailStr
    avatar_url: Optional[str] = None

class UserCreate(UserBase):
    password: Optional[str] = None  # Для OAuth пользователей может быть None

class UserUpdate(BaseModel):
    name: Optional[str] = None
    avatar_url: Optional[str] = None
    is_verified_author: Optional[bool] = None

class UserInDB(BaseModel):
    id: int
    name: str
    email: EmailStr
    avatar_url: Optional[str] = None
    registration_date: datetime
    is_verified_author: bool
    is_admin: bool
    hashed_password: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class User(UserBase):
    id: int
    registration_date: datetime
    is_verified_author: bool
    is_admin: bool

    model_config = ConfigDict(from_attributes=True)

class UserWithNews(User):
    news_count: Optional[int] = 0

class UserWithStats(User):
    news_count: int
    comments_count: int