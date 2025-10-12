from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.schemas.comment import Comment, CommentCreate, CommentUpdate
from app.crud import comment as comment_crud

router = APIRouter()

@router.post("/", response_model=Comment)
def create_comment(comment_in: CommentCreate, db: Session = Depends(get_db)):
    return comment_crud.comment.create(db, obj_in=comment_in)

@router.get("/", response_model=List[Comment])
def read_comments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    comments = comment_crud.comment.get_multi(db, skip=skip, limit=limit)
    return comments

@router.get("/{comment_id}", response_model=Comment)
def read_comment(comment_id: int, db: Session = Depends(get_db)):
    comment = comment_crud.comment.get(db, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment

@router.put("/{comment_id}", response_model=Comment)
def update_comment(comment_id: int, comment_in: CommentUpdate, db: Session = Depends(get_db)):
    comment = comment_crud.comment.get(db, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment_crud.comment.update(db, db_obj=comment, obj_in=comment_in.dict(exclude_unset=True))

@router.delete("/{comment_id}")
def delete_comment(comment_id: int, db: Session = Depends(get_db)):
    comment = comment_crud.comment.get(db, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    comment_crud.comment.remove(db, id=comment_id)
    return {"message": "Comment deleted successfully"}