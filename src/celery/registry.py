from .app import celery_app
from ..tasks import user_tasks, address_tasks, credit_card_tasks

__all__ = ["celery_app"]
