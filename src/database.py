import logging
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker, Session

from .config import config
from .models import Base

logger = logging.getLogger(__name__)


class DatabaseManager:
    def __init__(self):
        self.engine: Engine = create_engine(
            config.database.url,
            echo=config.debug,
            pool_pre_ping=True,
            pool_recycle=300,
        )
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )

    def create_tables(self) -> None:
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=self.engine)
        logger.info("Database tables created successfully")

    def drop_tables(self) -> None:
        logger.info("Dropping database tables...")
        Base.metadata.drop_all(bind=self.engine)
        logger.info("Database tables dropped successfully")

    @contextmanager
    def get_session(self) -> Generator[Session, None, None]:
        # Context manager ensures session is properly closed and rolled back on error
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def get_session_factory(self) -> sessionmaker:
        return self.SessionLocal


db_manager = DatabaseManager()
