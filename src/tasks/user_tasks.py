import logging
from typing import List, Dict, Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..celery_app import celery_app
from ..database import db_manager
from ..models import User
from ..api_clients import FakerAPIClient
from ..config import config

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def fetch_and_store_users(self):
    logger.info("Starting user fetch and store task")

    try:
        client = FakerAPIClient(
            base_url=config.api.fakerapi_base_url,
            timeout=config.api.request_timeout
        )

        users_data = client.fetch_users(quantity=20)
        logger.info(f"Fetched {len(users_data)} users from API")

        stored_count = _store_users_in_db(users_data)

        logger.info(f"Successfully stored {stored_count} users in database")
        return {
            "status": "success",
            "fetched_count": len(users_data),
            "stored_count": stored_count
        }

    except Exception as exc:
        logger.error(f"User fetch task failed: {str(exc)}")
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying in {self.default_retry_delay} seconds...")
            raise self.retry(exc=exc)
        raise


def _store_users_in_db(users_data: List[Dict[str, Any]]) -> int:
    stored_count = 0

    with db_manager.get_session() as session:
        for user_data in users_data:
            try:
                # FakerAPI uses 'id' as the external identifier
                external_id = user_data.get("id")
                if not external_id:
                    logger.warning("User data missing ID, skipping")
                    continue

                # Check if user already exists
                existing_user = session.query(User).filter_by(
                    external_id=external_id
                ).first()

                if existing_user:
                    # Update existing user
                    _update_user_from_data(existing_user, user_data)
                    logger.debug(f"Updated existing user {external_id}")
                else:
                    # Create new user
                    new_user = _create_user_from_data(user_data)
                    session.add(new_user)
                    logger.debug(f"Created new user {external_id}")

                stored_count += 1

            except IntegrityError as e:
                logger.warning(f"Integrity error for user {user_data.get('id')}: {str(e)}")
                session.rollback()
            except Exception as e:
                logger.error(f"Error storing user {user_data.get('id')}: {str(e)}")
                session.rollback()

    return stored_count


def _create_user_from_data(user_data: Dict[str, Any]) -> User:
    # FakerAPI data structure mapping
    return User(
        external_id=user_data["id"],
        name=f"{user_data.get('firstname', '')} {user_data.get('lastname', '')}".strip(),
        username=user_data.get("username", ""),
        email=user_data.get("email", ""),
        phone=user_data.get("phone"),
        website=user_data.get("website"),
        # FakerAPI doesn't have company data, so we'll leave these as None
        company_name=None,
        company_catch_phrase=None,
        company_bs=None,
    )


def _update_user_from_data(user: User, user_data: Dict[str, Any]) -> None:
    # Update with FakerAPI data structure
    new_name = f"{user_data.get('firstname', '')} {user_data.get('lastname', '')}".strip()
    if new_name:
        user.name = new_name

    user.username = user_data.get("username", user.username)
    user.email = user_data.get("email", user.email)
    user.phone = user_data.get("phone", user.phone)
    user.website = user_data.get("website", user.website)

    # FakerAPI doesn't have company data, so we keep existing values
