import logging
from typing import List, Dict, Any

from sqlalchemy.exc import IntegrityError

from ..interfaces.service import ICreditCardService
from ..interfaces.repository import ICreditCardRepository, IUserRepository

logger = logging.getLogger(__name__)


class CreditCardService(ICreditCardService):
    def __init__(
        self,
        credit_card_repository: ICreditCardRepository,
        user_repository: IUserRepository,
    ):
        self._credit_card_repository = credit_card_repository
        self._user_repository = user_repository

    def store_credit_cards_for_user(
        self, user_id: int, cards_data: List[Dict[str, Any]]
    ) -> int:
        user = self._user_repository.get_by_id(user_id)
        if not user:
            logger.warning(f"User {user_id} not found")
            return 0

        stored_count = 0
        for card_data in cards_data:
            try:
                card_data["user_id"] = user_id
                self._credit_card_repository.create(card_data)
                stored_count += 1
            except IntegrityError as e:
                logger.warning(
                    f"Integrity error for credit card (user {user_id}): {str(e)}"
                )
            except Exception as e:
                logger.error(f"Error storing credit card for user {user_id}: {str(e)}")

        return stored_count

    def get_credit_cards_by_user_id(self, user_id: int):
        return self._credit_card_repository.get_by_user_id(user_id)

    def delete_credit_cards_by_user_id(self, user_id: int) -> int:
        return self._credit_card_repository.delete_by_user_id(user_id)

    def delete_all_credit_cards(self) -> int:
        return self._credit_card_repository.delete_all()
