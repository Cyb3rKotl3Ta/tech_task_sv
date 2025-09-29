import logging

from ..celery import celery_app
from ..api_clients import FakerAPIClient
from ..config import config
from ..container import container

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def fetch_and_store_users(self):
    logger.info("Starting user fetch and store task")

    try:
        client = FakerAPIClient(
            base_url=config.api.fakerapi_base_url, timeout=config.api.request_timeout
        )

        users_data = client.fetch_users(quantity=20)
        logger.info(f"Fetched {len(users_data)} users from API")

        stored_count = container.user_service.store_users(users_data)

        logger.info(f"Successfully stored {stored_count} users in database")
        return {
            "status": "success",
            "fetched_count": len(users_data),
            "stored_count": stored_count,
        }

    except Exception as exc:
        logger.error(f"User fetch task failed: {str(exc)}")
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying in {self.default_retry_delay} seconds...")
            raise self.retry(exc=exc)
        raise
