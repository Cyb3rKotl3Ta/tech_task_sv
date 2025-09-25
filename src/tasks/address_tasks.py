import logging
import random
from typing import List, Dict, Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..celery_app import celery_app
from ..database import db_manager
from ..models import User, Address
from ..api_clients import FakerAPIClient
from ..config import config

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def fetch_and_store_addresses_for_users(self):
    logger.info("Starting address fetch and store task")

    try:
        users_needing_addresses = _get_users_needing_addresses()

        if not users_needing_addresses:
            logger.info("No users need additional addresses")
            return {"status": "success", "processed_users": 0, "stored_addresses": 0}

        logger.info(f"Found {len(users_needing_addresses)} users needing addresses")

        client = FakerAPIClient(
            base_url=config.api.fakerapi_base_url,
            timeout=config.api.request_timeout
        )

        total_stored = 0
        processed_users = 0

        for user_id in users_needing_addresses:
            try:
                addresses_to_fetch = random.randint(1, 3)
                addresses_data = client.fetch_addresses(quantity=addresses_to_fetch)

                stored_count = _store_addresses_for_user(user_id, addresses_data)
                total_stored += stored_count
                processed_users += 1

                logger.debug(f"Stored {stored_count} addresses for user {user_id}")

            except Exception as e:
                logger.error(f"Failed to process addresses for user {user_id}: {str(e)}")

        logger.info(f"Successfully processed {processed_users} users, stored {total_stored} addresses")
        return {"status": "success", "processed_users": processed_users, "stored_addresses": total_stored}

    except Exception as exc:
        logger.error(f"Address fetch task failed: {str(exc)}")
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying in {self.default_retry_delay} seconds...")
            raise self.retry(exc=exc)
        raise


@celery_app.task(bind=True, max_retries=3, default_retry_delay=30)
def fetch_and_store_address_for_user(self, user_id: int):
    logger.info(f"Fetching address for user {user_id}")

    try:
        # Initialize API client
        client = FakerAPIClient(
            base_url=config.api.fakerapi_base_url,
            timeout=config.api.request_timeout
        )

        # Fetch address data
        address_data = client.fetch_single_address()

        # Store address for user
        stored_count = _store_addresses_for_user(user_id, [address_data])

        logger.info(f"Successfully stored {stored_count} address for user {user_id}")
        return {
            "status": "success",
            "user_id": user_id,
            "stored_addresses": stored_count
        }

    except Exception as exc:
        logger.error(f"Address fetch task for user {user_id} failed: {str(exc)}")
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying in {self.default_retry_delay} seconds...")
            raise self.retry(exc=exc)
        raise


def _get_users_needing_addresses(max_addresses_per_user: int = 3) -> List[int]:
    with db_manager.get_session() as session:
        # Get ALL users - every user should have addresses
        user_ids = session.query(User.id).all()
        return [user_id[0] for user_id in user_ids]


def _store_addresses_for_user(user_id: int, addresses_data: List[Dict[str, Any]]) -> int:
    stored_count = 0

    with db_manager.get_session() as session:
        # Verify user exists
        user = session.query(User).filter_by(id=user_id).first()
        if not user:
            logger.warning(f"User {user_id} not found")
            return 0

        for address_data in addresses_data:
            try:
                new_address = _create_address_from_data(user_id, address_data)
                session.add(new_address)
                stored_count += 1

            except IntegrityError as e:
                logger.warning(f"Integrity error for address (user {user_id}): {str(e)}")
                session.rollback()
            except Exception as e:
                logger.error(f"Error storing address for user {user_id}: {str(e)}")
                session.rollback()

    return stored_count


def _create_address_from_data(user_id: int, address_data: Dict[str, Any]) -> Address:
    # FakerAPI address data structure mapping
    return Address(
        user_id=user_id,
        street_name=address_data.get("street"),
        street_address=f"{address_data.get('buildingNumber', '')} {address_data.get('street', '')}".strip(),
        secondary_address=None,  # FakerAPI doesn't provide this
        building_number=address_data.get("buildingNumber"),
        mail_box=None,  # FakerAPI doesn't provide this
        community=None,  # FakerAPI doesn't provide this
        zip_code=address_data.get("zipcode"),
        zip=address_data.get("zipcode"),
        postcode=address_data.get("zipcode"),
        time_zone=None,  # FakerAPI doesn't provide this
        street_suffix=None,  # FakerAPI doesn't provide this
        city_suffix=None,  # FakerAPI doesn't provide this
        city_prefix=None,  # FakerAPI doesn't provide this
        state=address_data.get("county"),  # FakerAPI uses 'county'
        state_abbr=None,  # FakerAPI doesn't provide this
        country=address_data.get("country"),
        country_code=address_data.get("country_code"),
        latitude=float(address_data["latitude"]) if address_data.get("latitude") else None,
        longitude=float(address_data["longitude"]) if address_data.get("longitude") else None,
        full_address=f"{address_data.get('buildingNumber', '')} {address_data.get('street', '')}, {address_data.get('city', '')}, {address_data.get('county', '')} {address_data.get('zipcode', '')}, {address_data.get('country', '')}".strip(),
    )
