import logging
import random

from ..celery import celery_app
from ..api_clients import FakerAPIClient
from ..config import config
from ..container import container

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def fetch_and_store_addresses_for_users(self):
    logger.info("Starting address fetch and store task")

    try:
        users_needing_addresses = container.user_service.get_all_user_ids()

        if not users_needing_addresses:
            logger.info("No users found, fetching users first")
            from .user_tasks import fetch_and_store_users

            user_result = fetch_and_store_users.apply()
            logger.info(f"Fetched users: {user_result.result}")

            # Try again after fetching users
            users_needing_addresses = container.user_service.get_all_user_ids()

            if not users_needing_addresses:
                logger.warning("Still no users found after fetching")
                return {
                    "status": "success",
                    "processed_users": 0,
                    "stored_addresses": 0,
                }

        logger.info(f"Found {len(users_needing_addresses)} users needing addresses")

        client = FakerAPIClient(
            base_url=config.api.fakerapi_base_url, timeout=config.api.request_timeout
        )

        total_stored = 0
        processed_users = 0

        for user_id in users_needing_addresses:
            try:
                addresses_to_fetch = random.randint(1, 3)
                addresses_data = client.fetch_addresses(quantity=addresses_to_fetch)

                stored_count = container.address_service.store_addresses_for_user(
                    user_id, addresses_data
                )
                total_stored += stored_count
                processed_users += 1

                logger.debug(f"Stored {stored_count} addresses for user {user_id}")

            except Exception as e:
                logger.error(
                    f"Failed to process addresses for user {user_id}: {str(e)}"
                )

        logger.info(
            f"Successfully processed {processed_users} users, stored {total_stored} addresses"
        )
        return {
            "status": "success",
            "processed_users": processed_users,
            "stored_addresses": total_stored,
        }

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
        client = FakerAPIClient(
            base_url=config.api.fakerapi_base_url, timeout=config.api.request_timeout
        )

        address_data = client.fetch_single_address()

        stored_count = container.address_service.store_addresses_for_user(
            user_id, [address_data]
        )

        logger.info(f"Successfully stored {stored_count} address for user {user_id}")
        return {
            "status": "success",
            "user_id": user_id,
            "stored_addresses": stored_count,
        }

    except Exception as exc:
        logger.error(f"Address fetch task for user {user_id} failed: {str(exc)}")
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying in {self.default_retry_delay} seconds...")
            raise self.retry(exc=exc)
        raise
