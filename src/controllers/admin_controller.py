import logging

from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..interfaces.service import IUserService, IAddressService, ICreditCardService
from ..web.schemas import DeleteResponse

logger = logging.getLogger(__name__)


class AdminController:
    def __init__(
        self,
        user_service: IUserService,
        address_service: IAddressService,
        credit_card_service: ICreditCardService,
    ):
        self._user_service = user_service
        self._address_service = address_service
        self._credit_card_service = credit_card_service

    def delete_all_data(self) -> DeleteResponse:
        try:
            deleted_addresses = self._address_service.delete_all_addresses()
            deleted_credit_cards = self._credit_card_service.delete_all_credit_cards()
            deleted_users = self._user_service.delete_all_users()

            return DeleteResponse(
                message="All data deleted successfully",
                deleted_users=deleted_users,
                deleted_addresses=deleted_addresses,
                deleted_credit_cards=deleted_credit_cards,
            )
        except Exception as e:
            logger.error(f"Error deleting all data: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to delete all data")

    def delete_user_data(self, user_id: int) -> DeleteResponse:
        try:
            deleted_addresses = self._address_service.delete_addresses_by_user_id(
                user_id
            )
            deleted_credit_cards = (
                self._credit_card_service.delete_credit_cards_by_user_id(user_id)
            )
            user_deleted = self._user_service.delete_user(user_id)

            if not user_deleted:
                raise HTTPException(status_code=404, detail="User not found")

            return DeleteResponse(
                message=f"User {user_id} and related data deleted successfully",
                deleted_users=1,
                deleted_addresses=deleted_addresses,
                deleted_credit_cards=deleted_credit_cards,
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error deleting user {user_id}: {str(e)}")
            raise HTTPException(
                status_code=500, detail=f"Failed to delete user {user_id}"
            )
