from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship  # Добавьте этот импорт
from sqlalchemy.sql import func
from app.database.base_class import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    registration_date = Column(DateTime(timezone=True), server_default=func.now())
    is_verified_author = Column(Boolean, default=False)
    avatar = Column(String(500), nullable=True)
    
    # Relationships
    news = relationship("News", back_populates="author")
    comments = relationship("Comment", back_populates="author")