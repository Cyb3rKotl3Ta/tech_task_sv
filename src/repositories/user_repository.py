import logging
from typing import List, Optional, Dict, Any

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from ..interfaces.repository import IUserRepository
from ..models import User
from ..database import db_manager

logger = logging.getLogger(__name__)


class UserRepository(IUserRepository):
    def create(self, user_data: Dict[str, Any]) -> User:
        with db_manager.get_session() as session:
            user = User(
                external_id=user_data["id"],
                name=f"{user_data.get('firstname', '')} {user_data.get('lastname', '')}".strip(),
                username=user_data.get("username", ""),
                email=user_data.get("email", ""),
                phone=user_data.get("phone"),
                website=user_data.get("website"),
                company_name=None,
                company_catch_phrase=None,
                company_bs=None,
            )
            session.add(user)
            return user

    def get_by_external_id(self, external_id: int) -> Optional[User]:
        with db_manager.get_session() as session:
            return session.query(User).filter_by(external_id=external_id).first()

    def get_by_id(self, user_id: int) -> Optional[User]:
        with db_manager.get_session() as session:
            return session.query(User).filter_by(id=user_id).first()

    def get_all_ids(self) -> List[int]:
        with db_manager.get_session() as session:
            user_ids = session.query(User.id).all()
            return [user_id[0] for user_id in user_ids]

    def update(self, user: User, user_data: Dict[str, Any]) -> None:
        new_name = (
            f"{user_data.get('firstname', '')} {user_data.get('lastname', '')}".strip()
        )
        if new_name:
            user.name = new_name

        user.username = user_data.get("username", user.username)
        user.email = user_data.get("email", user.email)
        user.phone = user_data.get("phone", user.phone)
        user.website = user_data.get("website", user.website)

    def delete(self, user_id: int) -> bool:
        with db_manager.get_session() as session:
            user = session.query(User).filter_by(id=user_id).first()
            if user:
                session.delete(user)
                return True
            return False

    def get_all(self, skip: int = 0, limit: int = 20) -> List[User]:
        with db_manager.get_session() as session:
            return session.query(User).offset(skip).limit(limit).all()
