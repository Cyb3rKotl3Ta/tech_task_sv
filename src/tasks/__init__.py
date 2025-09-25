# Import all task modules to register them with Celery
from . import user_tasks  # noqa: F401
from . import address_tasks  # noqa: F401
from . import credit_card_tasks  # noqa: F401
