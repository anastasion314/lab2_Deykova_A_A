from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.schemas.user import User, UserCreate, UserUpdate
from app.crud.user import user as user_crud
from app.api.dependencies.auth import get_current_user, require_admin
from app.core.security import get_password_hash

router = APIRouter()

@router.post("/", response_model=User)
def create_user(
    user_in: UserCreate, 
    db: Session = Depends(get_db)
):
    user = user_crud.get_by_email(db, email=user_in.email)
    if user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_data = user_in.dict()
    if user_data.get("password"):
        user_data["hashed_password"] = get_password_hash(user_data.pop("password"))
    
    return user_crud.create(db, obj_in=user_data)

@router.get("/", response_model=List[User])
def read_users(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    users = user_crud.get_multi(db, skip=skip, limit=limit)
    return users

@router.get("/me", response_model=User)
def read_user_me(current_user = Depends(get_current_user)):
    return current_user

@router.get("/{user_id}", response_model=User)
def read_user(
    user_id: int, 
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    user = user_crud.get(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/me", response_model=User)
def update_user_me(
    user_in: UserUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return user_crud.update(
        db, 
        db_obj=current_user, 
        obj_in=user_in.dict(exclude_unset=True)
    )

@router.put("/{user_id}", response_model=User)
def update_user(
    user_id: int,
    user_in: UserUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    user = user_crud.get(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user_crud.update(
        db, 
        db_obj=user, 
        obj_in=user_in.dict(exclude_unset=True)
    )

@router.delete("/me")
def delete_user_me(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    user_crud.remove(db, id=current_user.id)
    return {"message": "User deleted successfully"}

@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    user = user_crud.get(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user_crud.remove(db, id=user_id)
    return {"message": "User deleted successfully"}

@router.post("/{user_id}/verify", dependencies=[Depends(require_admin)])
def verify_author(
    user_id: int,
    db: Session = Depends(get_db)
):
    user = user_crud.get(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_crud.update(
        db,
        db_obj=user,
        obj_in={"is_verified_author": True}
    )
    return {"message": "User verified as author"}

@router.post("/{user_id}/unverify", dependencies=[Depends(require_admin)])
def unverify_author(
    user_id: int,
    db: Session = Depends(get_db)
):
    user = user_crud.get(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_crud.update(
        db,
        db_obj=user,
        obj_in={"is_verified_author": False}
    )
    return {"message": "User verification revoked"}
