from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.crud.base import CRUDBase
from app.database.models.session import RefreshSession
from app.core.config import settings

class CRUDRefreshSession(CRUDBase[RefreshSession, dict, dict]):
    def get_by_token(self, db: Session, token: str) -> Optional[RefreshSession]:
        return (
            db.query(RefreshSession)
            .filter(
                RefreshSession.refresh_token == token,
                RefreshSession.is_active == True,
                RefreshSession.expires_at > datetime.utcnow()
            )
            .first()
        )
    
    def get_active_by_user(self, db: Session, user_id: int) -> List[RefreshSession]:
        return (
            db.query(RefreshSession)
            .filter(
                RefreshSession.user_id == user_id,
                RefreshSession.is_active == True,
                RefreshSession.expires_at > datetime.utcnow()
            )
            .all()
        )
    
    def create(self, db: Session, *, obj_in: dict) -> RefreshSession:
        expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        obj_in_data = {
            **obj_in,
            "expires_at": expires_at
        }
        return super().create(db, obj_in=obj_in_data)
    
    def deactivate(self, db: Session, session_id: int) -> Optional[RefreshSession]:
        session = self.get(db, session_id)
        if session:
            session.is_active = False
            db.commit()
            db.refresh(session)
        return session
    
    def deactivate_all_for_user(self, db: Session, user_id: int) -> int:
        result = (
            db.query(RefreshSession)
            .filter(RefreshSession.user_id == user_id)
            .update({"is_active": False})
        )
        db.commit()
        return result

refresh_session = CRUDRefreshSession(RefreshSession)
