import sys
import logging
from typing import Optional

import click
import uvicorn
from celery import Celery

from .database import db_manager
from .web.app import app
from .celery_app import celery_app

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@click.group()
def cli():
    pass


@cli.command()
@click.option('--host', default='0.0.0.0', help='Host to bind to')
@click.option('--port', default=8000, help='Port to bind to')
@click.option('--reload', is_flag=True, help='Enable auto-reload')
@click.option('--workers', default=1, help='Number of worker processes')
def web(host: str, port: int, reload: bool, workers: int):
    logger.info(f"Starting web server on {host}:{port}")

    if reload:
        uvicorn.run(
            "src.web.app:app",
            host=host,
            port=port,
            reload=reload
        )
    else:
        uvicorn.run(
            app,
            host=host,
            port=port,
            workers=workers
        )


@cli.command()
@click.option('--loglevel', default='info', help='Logging level')
@click.option('--concurrency', default=2, help='Number of concurrent workers')
def worker(loglevel: str, concurrency: int):
    logger.info(f"Starting Celery worker with concurrency {concurrency}")

    celery_app.worker_main([
        'worker',
        f'--loglevel={loglevel}',
        f'--concurrency={concurrency}'
    ])


@cli.command()
@click.option('--loglevel', default='info', help='Logging level')
def beat(loglevel: str):
    logger.info("Starting Celery beat scheduler")

    celery_app.worker_main([
        'beat',
        f'--loglevel={loglevel}'
    ])


@cli.command()
@click.option('--port', default=5555, help='Port for Flower')
def flower(port: int):
    logger.info(f"Starting Flower on port {port}")

    celery_app.worker_main([
        'flower',
        f'--port={port}'
    ])


@cli.command()
def init_db():
    logger.info("Initializing database tables...")
    try:
        db_manager.create_tables()
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {str(e)}")
        sys.exit(1)


@cli.command()
def drop_db():
    if click.confirm('Are you sure you want to drop all database tables?'):
        logger.info("Dropping database tables...")
        try:
            db_manager.drop_tables()
            logger.info("Database tables dropped successfully")
        except Exception as e:
            logger.error(f"Failed to drop database tables: {str(e)}")
            sys.exit(1)


@cli.command()
def check_config():
    from .config import config

    logger.info("Application Configuration:")
    logger.info(f"Database URL: {config.database.url}")
    logger.info(f"Redis URL: {config.redis.url}")
    logger.info(f"Debug Mode: {config.debug}")
    logger.info(f"Log Level: {config.log_level}")


if __name__ == "__main__":
    cli()
