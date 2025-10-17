from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.schemas.comment import Comment, CommentCreate, CommentUpdate
from app.crud.comment import comment as comment_crud
from app.api.dependencies.auth import (
    get_current_user, get_comment_owner, require_admin
)

router = APIRouter()

@router.post("/", response_model=Comment)
def create_comment(
    comment_in: CommentCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    comment_data = comment_in.dict()
    comment_data["author_id"] = current_user.id
    return comment_crud.create(db, obj_in=comment_data)

@router.get("/", response_model=List[Comment])
def read_comments(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    comments = comment_crud.get_multi(db, skip=skip, limit=limit)
    return comments

@router.get("/{comment_id}", response_model=Comment)
def read_comment(
    comment_id: int, 
    db: Session = Depends(get_db)
):
    comment = comment_crud.get(db, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment

@router.get("/news/{news_id}", response_model=List[Comment])
def read_comments_by_news(
    news_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    comments = comment_crud.get_multi_by_news(
        db, news_id=news_id, skip=skip, limit=limit
    )
    return comments

@router.put("/{comment_id}", response_model=Comment)
def update_comment(
    comment_id: int,
    comment_in: CommentUpdate,
    comment = Depends(get_comment_owner),
    db: Session = Depends(get_db)
):
    return comment_crud.update(
        db, 
        db_obj=comment, 
        obj_in=comment_in.dict(exclude_unset=True)
    )

@router.delete("/{comment_id}")
def delete_comment(
    comment_id: int,
    comment = Depends(get_comment_owner),
    db: Session = Depends(get_db)
):
    comment_crud.remove(db, id=comment_id)
    return {"message": "Comment deleted successfully"}

@router.delete("/admin/{comment_id}", dependencies=[Depends(require_admin)])
def admin_delete_comment(
    comment_id: int,
    db: Session = Depends(get_db)
):
    comment = comment_crud.get(db, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    comment_crud.remove(db, id=comment_id)
    return {"message": "Comment deleted by admin"}
