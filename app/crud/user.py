from typing import Optional
from sqlalchemy.orm import Session
from app.crud.base import CRUDBase
from app.database.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash

class CRUDUser(CRUDBase[User, UserCreate, UserUpdate]):
    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()
    
    def get_multi_by_verified(self, db: Session, *, is_verified: bool = True, skip: int = 0, limit: int = 100):
        return db.query(User).filter(User.is_verified_author == is_verified).offset(skip).limit(limit).all()
    
    def create(self, db: Session, *, obj_in: UserCreate) -> User:
        # ИСПРАВЛЕНИЕ: проверяем тип obj_in
        if hasattr(obj_in, 'dict'):
            obj_in_data = obj_in.dict()
        else:
            obj_in_data = obj_in  # если уже словарь
        
        if "password" in obj_in_data and obj_in_data["password"]:
            obj_in_data["hashed_password"] = get_password_hash(obj_in_data.pop("password"))
        
        return super().create(db, obj_in=obj_in_data)

user = CRUDUser(User)