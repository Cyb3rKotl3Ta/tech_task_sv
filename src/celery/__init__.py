from .app import celery_app
from . import registry  # noqa: F401

__all__ = ["celery_app"]
