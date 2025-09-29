import logging
from typing import List, Dict, Any

from sqlalchemy.exc import IntegrityError

from ..interfaces.service import IAddressService
from ..interfaces.repository import IAddressRepository, IUserRepository

logger = logging.getLogger(__name__)


class AddressService(IAddressService):
    def __init__(
        self, address_repository: IAddressRepository, user_repository: IUserRepository
    ):
        self._address_repository = address_repository
        self._user_repository = user_repository

    def store_addresses_for_user(
        self, user_id: int, addresses_data: List[Dict[str, Any]]
    ) -> int:
        user = self._user_repository.get_by_id(user_id)
        if not user:
            logger.warning(f"User {user_id} not found")
            return 0

        stored_count = 0
        for address_data in addresses_data:
            try:
                address_data["user_id"] = user_id
                self._address_repository.create(address_data)
                stored_count += 1
            except IntegrityError as e:
                logger.warning(
                    f"Integrity error for address (user {user_id}): {str(e)}"
                )
            except Exception as e:
                logger.error(f"Error storing address for user {user_id}: {str(e)}")

        return stored_count

    def get_addresses_by_user_id(self, user_id: int):
        return self._address_repository.get_by_user_id(user_id)

    def delete_addresses_by_user_id(self, user_id: int) -> int:
        return self._address_repository.delete_by_user_id(user_id)

    def delete_all_addresses(self) -> int:
        return self._address_repository.delete_all()
