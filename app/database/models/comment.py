from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base_class import Base

class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    
    # Связь с новостью
    news_id = Column(Integer, ForeignKey("news.id", ondelete="CASCADE"), nullable=False)
    
    # Связь с автором комментария (пользователем)
    author_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Дата публикации комментария
    publication_date = Column(DateTime(timezone=True), server_default=func.now())
    
    # Связи
    news = relationship("News", back_populates="comments")
    author = relationship("User", back_populates="comments")
    
    def __repr__(self):
        return f"<Comment(id={self.id}, news_id={self.news_id}, author_id={self.author_id})>"