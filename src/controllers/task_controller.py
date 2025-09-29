import logging

from fastapi import HTTPException

from ..interfaces.service import IUserService, IAddressService, ICreditCardService
from ..interfaces.api_client import IAPIClient
from ..tasks.user_tasks import fetch_and_store_users
from ..tasks.address_tasks import fetch_and_store_addresses_for_users
from ..tasks.credit_card_tasks import fetch_and_store_credit_cards_for_users
from ..web.schemas import TaskResponse

logger = logging.getLogger(__name__)


class TaskController:
    def __init__(
        self,
        user_service: IUserService,
        address_service: IAddressService,
        credit_card_service: ICreditCardService,
        api_client: IAPIClient,
    ):
        self._user_service = user_service
        self._address_service = address_service
        self._credit_card_service = credit_card_service
        self._api_client = api_client

    def trigger_fetch_users(self) -> TaskResponse:
        try:
            logger.info("Starting async user fetch task execution")
            task = fetch_and_store_users.delay()

            return TaskResponse(
                task_id=task.id,
                message="User fetch task queued successfully",
                status="queued",
            )
        except Exception as e:
            logger.error(f"Failed to queue user fetch task: {str(e)}")
            try:
                logger.info("Falling back to synchronous execution")
                result = fetch_and_store_users.apply()
                return TaskResponse(
                    task_id="sync-fallback",
                    message=f"User fetch completed synchronously: {result.result}",
                    status="completed",
                )
            except Exception as sync_e:
                logger.error(f"Both async and sync execution failed: {str(sync_e)}")
                raise HTTPException(
                    status_code=500,
                    detail=f"Failed to execute user fetch task: {str(sync_e)}",
                )

    def trigger_fetch_addresses(self) -> TaskResponse:
        try:
            logger.info("Starting async address fetch task execution")

            # First ensure we have users, then fetch addresses
            user_task = fetch_and_store_users.delay()
            address_task = fetch_and_store_addresses_for_users.delay()

            return TaskResponse(
                task_id=f"{user_task.id},{address_task.id}",
                message="User and address fetch tasks queued successfully",
                status="queued",
            )
        except Exception as e:
            logger.error(f"Failed to queue address fetch task: {str(e)}")
            try:
                logger.info("Falling back to synchronous execution")
                user_result = fetch_and_store_users.apply()
                address_result = fetch_and_store_addresses_for_users.apply()
                return TaskResponse(
                    task_id="sync-fallback",
                    message=f"User and address fetch completed synchronously: users={user_result.result}, addresses={address_result.result}",
                    status="completed",
                )
            except Exception as sync_e:
                logger.error(f"Both async and sync execution failed: {str(sync_e)}")
                raise HTTPException(
                    status_code=500,
                    detail=f"Failed to execute address fetch task: {str(sync_e)}",
                )

    def trigger_fetch_credit_cards(self) -> TaskResponse:
        try:
            logger.info("Starting async credit card fetch task execution")

            # First ensure we have users, then fetch credit cards
            user_task = fetch_and_store_users.delay()
            credit_card_task = fetch_and_store_credit_cards_for_users.delay()

            return TaskResponse(
                task_id=f"{user_task.id},{credit_card_task.id}",
                message="User and credit card fetch tasks queued successfully",
                status="queued",
            )
        except Exception as e:
            logger.error(f"Failed to queue credit card fetch task: {str(e)}")
            try:
                logger.info("Falling back to synchronous execution")
                user_result = fetch_and_store_users.apply()
                credit_card_result = fetch_and_store_credit_cards_for_users.apply()
                return TaskResponse(
                    task_id="sync-fallback",
                    message=f"User and credit card fetch completed synchronously: users={user_result.result}, credit_cards={credit_card_result.result}",
                    status="completed",
                )
            except Exception as sync_e:
                logger.error(f"Both async and sync execution failed: {str(sync_e)}")
                raise HTTPException(
                    status_code=500,
                    detail=f"Failed to execute credit card fetch task: {str(sync_e)}",
                )

    def trigger_fetch_all(self) -> TaskResponse:
        try:
            logger.info("Starting async fetch all tasks execution")
            user_task = fetch_and_store_users.delay()
            address_task = fetch_and_store_addresses_for_users.delay()
            credit_card_task = fetch_and_store_credit_cards_for_users.delay()

            return TaskResponse(
                task_id=f"{user_task.id},{address_task.id},{credit_card_task.id}",
                message="All fetch tasks queued successfully",
                status="queued",
            )
        except Exception as e:
            logger.error(f"Failed to queue fetch all tasks: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to execute fetch all tasks: {str(e)}",
            )
