from sqlalchemy import Boolean, Column, Integer, String, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base_class import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    avatar_url = Column(String(500), nullable=True)
    registration_date = Column(DateTime(timezone=True), server_default=func.now())
    is_verified_author = Column(Boolean, default=False)
    is_admin = Column(Boolean, default=False)
    
    # Для локальной аутентификации
    hashed_password = Column(String(255), nullable=True)
    
    # Связи
    news = relationship("News", back_populates="author", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="author", cascade="all, delete-orphan")
    
    def can_edit_news(self, news_author_id: int) -> bool:
        return self.is_admin or self.id == news_author_id
    
    def can_edit_comment(self, comment_author_id: int) -> bool:
        return self.is_admin or self.id == comment_author_id
    
    def can_create_news(self) -> bool:
        return self.is_verified_author or self.is_admin
    
    def __repr__(self):
        return f"<User(id={self.id}, name='{self.name}', email='{self.email}')>"