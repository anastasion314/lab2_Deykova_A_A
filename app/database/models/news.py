from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base_class import Base

class News(Base):
    __tablename__ = "news"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    content = Column(Text, nullable=False)
    cover_image = Column(String(500), nullable=True)  # URL к обложке
    
    # Связь с автором (пользователем)
    author_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Дата публикации
    publication_date = Column(DateTime(timezone=True), server_default=func.now())
    
    # Связи
    author = relationship("User", back_populates="news")
    comments = relationship("Comment", back_populates="news", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<News(id={self.id}, title='{self.title}', author_id={self.author_id})>"