import logging
import random
from typing import List, Dict, Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..celery_app import celery_app
from ..database import db_manager
from ..models import User, CreditCard
from ..api_clients import FakerAPIClient
from ..config import config

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def fetch_and_store_credit_cards_for_users(self):
    logger.info("Starting credit card fetch and store task")

    try:
        # Get users without credit cards or with few credit cards
        users_needing_cards = _get_users_needing_credit_cards()

        if not users_needing_cards:
            logger.info("No users need additional credit cards")
            return {"status": "success", "processed_users": 0, "stored_cards": 0}

        logger.info(f"Found {len(users_needing_cards)} users needing credit cards")

        # Initialize API client
        client = FakerAPIClient(
            base_url=config.api.fakerapi_base_url,
            timeout=config.api.request_timeout
        )

        total_stored = 0
        processed_users = 0

        for user_id in users_needing_cards:
            try:
                # Fetch random number of credit cards (1-2 per user)
                cards_to_fetch = random.randint(1, 2)
                cards_data = client.fetch_credit_cards(quantity=cards_to_fetch)

                stored_count = _store_credit_cards_for_user(user_id, cards_data)
                total_stored += stored_count
                processed_users += 1

                logger.debug(f"Stored {stored_count} credit cards for user {user_id}")

            except Exception as e:
                logger.error(f"Failed to process credit cards for user {user_id}: {str(e)}")

        logger.info(f"Successfully processed {processed_users} users, stored {total_stored} credit cards")
        return {
            "status": "success",
            "processed_users": processed_users,
            "stored_cards": total_stored
        }

    except Exception as exc:
        logger.error(f"Credit card fetch task failed: {str(exc)}")
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying in {self.default_retry_delay} seconds...")
            raise self.retry(exc=exc)
        raise


@celery_app.task(bind=True, max_retries=3, default_retry_delay=30)
def fetch_and_store_credit_card_for_user(self, user_id: int):
    logger.info(f"Fetching credit card for user {user_id}")

    try:
        # Initialize API client
        client = FakerAPIClient(
            base_url=config.api.fakerapi_base_url,
            timeout=config.api.request_timeout
        )

        # Fetch credit card data
        card_data = client.fetch_single_credit_card()

        # Store credit card for user
        stored_count = _store_credit_cards_for_user(user_id, [card_data])

        logger.info(f"Successfully stored {stored_count} credit card for user {user_id}")
        return {
            "status": "success",
            "user_id": user_id,
            "stored_cards": stored_count
        }

    except Exception as exc:
        logger.error(f"Credit card fetch task for user {user_id} failed: {str(exc)}")
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying in {self.default_retry_delay} seconds...")
            raise self.retry(exc=exc)
        raise


def _get_users_needing_credit_cards(max_cards_per_user: int = 2) -> List[int]:
    with db_manager.get_session() as session:
        # Get ALL users - every user should have credit cards
        user_ids = session.query(User.id).all()
        return [user_id[0] for user_id in user_ids]


def _store_credit_cards_for_user(user_id: int, cards_data: List[Dict[str, Any]]) -> int:
    stored_count = 0

    with db_manager.get_session() as session:
        # Verify user exists
        user = session.query(User).filter_by(id=user_id).first()
        if not user:
            logger.warning(f"User {user_id} not found")
            return 0

        for card_data in cards_data:
            try:
                new_card = _create_credit_card_from_data(user_id, card_data)
                session.add(new_card)
                stored_count += 1

            except IntegrityError as e:
                logger.warning(f"Integrity error for credit card (user {user_id}): {str(e)}")
                session.rollback()
            except Exception as e:
                logger.error(f"Error storing credit card for user {user_id}: {str(e)}")
                session.rollback()

    return stored_count


def _create_credit_card_from_data(user_id: int, card_data: Dict[str, Any]) -> CreditCard:
    # FakerAPI credit card data structure mapping
    return CreditCard(
        user_id=user_id,
        credit_card_number=card_data.get("number"),  # FakerAPI uses 'number'
        credit_card_type=card_data.get("type"),  # FakerAPI uses 'type'
    )
