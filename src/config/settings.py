import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


@dataclass
class DatabaseConfig:
    host: str = os.getenv("DB_HOST", "localhost")
    port: int = int(os.getenv("DB_PORT", "5432"))
    username: str = os.getenv("DB_USERNAME", "postgres")
    password: str = os.getenv("DB_PASSWORD", "password")
    database: str = os.getenv("DB_NAME", "user_data")

    @property
    def url(self) -> str:
        return f"postgresql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"


@dataclass
class RedisConfig:
    host: str = os.getenv("REDIS_HOST", "localhost")
    port: int = int(os.getenv("REDIS_PORT", "6379"))
    db: int = int(os.getenv("REDIS_DB", "0"))
    password: Optional[str] = os.getenv("REDIS_PASSWORD")

    @property
    def url(self) -> str:
        auth = f":{self.password}@" if self.password else ""
        return f"redis://{auth}{self.host}:{self.port}/{self.db}"


@dataclass
class CeleryConfig:
    task_serializer: str = "json"
    result_serializer: str = "json"
    timezone: str = "UTC"
    enable_utc: bool = True

    def __post_init__(self):
        # Initialize broker/backend URLs from Redis config to avoid mutable defaults
        redis_config = RedisConfig()
        self.broker_url = redis_config.url
        self.result_backend = redis_config.url
        self.accept_content = ["json"]


@dataclass
class APIConfig:
    fakerapi_base_url: str = "https://fakerapi.it/api/v1"
    request_timeout: int = 30


@dataclass
class AppConfig:
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    def __post_init__(self):
        # Initialize config objects to avoid mutable default errors
        self.database = DatabaseConfig()
        self.redis = RedisConfig()
        self.celery = CeleryConfig()
        self.api = APIConfig()


config = AppConfig()
