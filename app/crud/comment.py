from typing import List
from sqlalchemy.orm import Session
from app.crud.base import CRUDBase
from app.database.models.comment import Comment
from app.schemas.comment import CommentCreate, CommentUpdate

class CRUDComment(CRUDBase[Comment, CommentCreate, CommentUpdate]):
    def get_multi_by_news(
        self, db: Session, *, news_id: int, skip: int = 0, limit: int = 100
    ) -> List[Comment]:
        return (
            db.query(Comment)
            .filter(Comment.news_id == news_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_multi_by_author(
        self, db: Session, *, author_id: int, skip: int = 0, limit: int = 100
    ) -> List[Comment]:
        return (
            db.query(Comment)
            .filter(Comment.author_id == author_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def create(self, db: Session, *, obj_in: CommentCreate) -> Comment:
        obj_in_data = obj_in.dict()
        return super().create(db, obj_in=obj_in_data)

comment = CRUDComment(Comment)
