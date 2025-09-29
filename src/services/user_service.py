import logging
from typing import List, Dict, Any

from sqlalchemy.exc import IntegrityError

from ..interfaces.service import IUserService
from ..interfaces.repository import IUserRepository

logger = logging.getLogger(__name__)


class UserService(IUserService):
    def __init__(self, user_repository: IUserRepository):
        self._user_repository = user_repository

    def store_users(self, users_data: List[Dict[str, Any]]) -> int:
        stored_count = 0

        for user_data in users_data:
            try:
                external_id = user_data.get("id")
                if not external_id:
                    logger.warning("User data missing ID, skipping")
                    continue

                existing_user = self._user_repository.get_by_external_id(external_id)

                if existing_user:
                    self._user_repository.update(existing_user, user_data)
                    logger.debug(f"Updated existing user {external_id}")
                else:
                    self._user_repository.create(user_data)
                    logger.debug(f"Created new user {external_id}")

                stored_count += 1

            except IntegrityError as e:
                logger.warning(
                    f"Integrity error for user {user_data.get('id')}: {str(e)}"
                )
            except Exception as e:
                logger.error(f"Error storing user {user_data.get('id')}: {str(e)}")

        return stored_count

    def get_all_user_ids(self) -> List[int]:
        return self._user_repository.get_all_ids()

    def get_user_by_id(self, user_id: int):
        return self._user_repository.get_by_id(user_id)

    def get_users(self, skip: int = 0, limit: int = 20):
        return self._user_repository.get_all(skip, limit)

    def delete_user(self, user_id: int) -> bool:
        return self._user_repository.delete(user_id)

    def delete_all_users(self) -> int:
        from ..database import db_manager
        from ..models import User

        with db_manager.get_session() as session:
            count = session.query(User).count()
            session.query(User).delete()
            return count
