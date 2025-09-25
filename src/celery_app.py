import logging
from celery import Celery
from celery.schedules import crontab

from .config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

celery_app = Celery(
    "user_data_app",
    broker=config.celery.broker_url,
    backend=config.celery.result_backend,
)

# Import after celery app creation to avoid circular imports
from . import tasks  # noqa: E402

celery_app.conf.update(
    task_serializer=config.celery.task_serializer,
    accept_content=config.celery.accept_content,
    result_serializer=config.celery.result_serializer,
    timezone=config.celery.timezone,
    enable_utc=config.celery.enable_utc,
    broker_connection_retry_on_startup=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    worker_disable_rate_limits=False,
    task_compression='gzip',
    result_compression='gzip',
    result_expires=3600,
    task_default_queue='celery',
    task_default_exchange='celery',
    task_default_routing_key='celery',
)

celery_app.conf.beat_schedule = {
    'fetch-users-every-30-minutes': {
        'task': 'src.tasks.user_tasks.fetch_and_store_users',
        'schedule': crontab(minute='*/30'),
        'options': {'queue': 'users'}
    },
    'fetch-addresses-hourly': {
        'task': 'src.tasks.address_tasks.fetch_and_store_addresses_for_users',
        'schedule': crontab(minute=0),
        'options': {'queue': 'addresses'}
    },
    'fetch-credit-cards-every-2-hours': {
        'task': 'src.tasks.credit_card_tasks.fetch_and_store_credit_cards_for_users',
        'schedule': crontab(minute=0, hour='*/2'),
        'options': {'queue': 'credit_cards'}
    },
}

if __name__ == '__main__':
    celery_app.start()
