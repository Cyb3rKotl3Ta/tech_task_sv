import logging
from typing import List, Dict, Any

from sqlalchemy.orm import Session

from ..interfaces.repository import ICreditCardRepository
from ..models import CreditCard
from ..database import db_manager

logger = logging.getLogger(__name__)


class CreditCardRepository(ICreditCardRepository):
    def create(self, card_data: Dict[str, Any]) -> CreditCard:
        with db_manager.get_session() as session:
            card = CreditCard(
                user_id=card_data["user_id"],
                credit_card_number=card_data.get("number"),
                credit_card_type=card_data.get("type"),
            )
            session.add(card)
            return card

    def get_by_user_id(self, user_id: int) -> List[CreditCard]:
        with db_manager.get_session() as session:
            return session.query(CreditCard).filter_by(user_id=user_id).all()

    def delete_by_user_id(self, user_id: int) -> int:
        with db_manager.get_session() as session:
            count = session.query(CreditCard).filter_by(user_id=user_id).count()
            session.query(CreditCard).filter_by(user_id=user_id).delete()
            return count

    def delete_all(self) -> int:
        with db_manager.get_session() as session:
            count = session.query(CreditCard).count()
            session.query(CreditCard).delete()
            return count
