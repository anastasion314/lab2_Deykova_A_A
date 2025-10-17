from typing import List
from sqlalchemy.orm import Session
from app.crud.base import CRUDBase
from app.database.models.news import News
from app.schemas.news import NewsCreate, NewsUpdate

class CRUDNews(CRUDBase[News, NewsCreate, NewsUpdate]):
    def get_multi_by_author(
        self, db: Session, *, author_id: int, skip: int = 0, limit: int = 100
    ) -> List[News]:
        return (
            db.query(News)
            .filter(News.author_id == author_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_multi_with_author(
        self, db: Session, *, skip: int = 0, limit: int = 100
    ) -> List[News]:
        return db.query(News).offset(skip).limit(limit).all()
    
    def create(self, db: Session, *, obj_in: NewsCreate) -> News:
        obj_in_data = obj_in.dict()
        return super().create(db, obj_in=obj_in_data)

news = CRUDNews(News)
