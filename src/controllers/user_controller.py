import logging
from typing import List

from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc

from ..interfaces.service import IUserService, IAddressService, ICreditCardService
from ..models import User
from ..web.schemas import UserResponse

logger = logging.getLogger(__name__)


class UserController:
    def __init__(
        self,
        user_service: IUserService,
        address_service: IAddressService,
        credit_card_service: ICreditCardService,
    ):
        self._user_service = user_service
        self._address_service = address_service
        self._credit_card_service = credit_card_service

    def get_statistics(self, db: Session) -> dict:
        try:
            from ..models import Address, CreditCard

            total_users = db.query(User).count()
            total_addresses = db.query(Address).count()
            total_credit_cards = db.query(CreditCard).count()

            users_with_addresses = db.query(User).join(Address).distinct().count()
            users_with_cards = db.query(User).join(CreditCard).distinct().count()

            avg_addresses_per_user = (
                total_addresses / total_users if total_users > 0 else 0.0
            )
            avg_cards_per_user = (
                total_credit_cards / total_users if total_users > 0 else 0.0
            )

            return {
                "total_users": total_users,
                "total_addresses": total_addresses,
                "total_credit_cards": total_credit_cards,
                "users_with_addresses": users_with_addresses,
                "users_with_cards": users_with_cards,
                "avg_addresses_per_user": avg_addresses_per_user,
                "avg_cards_per_user": avg_cards_per_user,
            }
        except Exception as e:
            logger.error(f"Error getting statistics: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to fetch statistics")

    def get_users(
        self, db: Session, skip: int = 0, limit: int = 20
    ) -> List[UserResponse]:
        try:
            users = (
                db.query(User)
                .options(joinedload(User.addresses), joinedload(User.credit_cards))
                .offset(skip)
                .limit(limit)
                .all()
            )
            return [UserResponse.from_orm(user) for user in users]
        except Exception as e:
            logger.error(f"Users API error: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to fetch users")

    def get_user_by_id(self, db: Session, user_id: int) -> UserResponse:
        try:
            user = (
                db.query(User)
                .options(joinedload(User.addresses), joinedload(User.credit_cards))
                .filter(User.id == user_id)
                .first()
            )

            if not user:
                raise HTTPException(status_code=404, detail="User not found")

            return UserResponse.from_orm(user)
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"User API error: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to fetch user")

    def get_recent_users(self, db: Session, limit: int = 5) -> List[User]:
        try:
            return db.query(User).order_by(desc(User.created_at)).limit(limit).all()
        except Exception as e:
            logger.error(f"Error getting recent users: {str(e)}")
            return []

    def delete_user(self, user_id: int) -> bool:
        try:
            return self._user_service.delete_user(user_id)
        except Exception as e:
            logger.error(f"Error deleting user {user_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to delete user")

    def delete_all_users(self) -> int:
        try:
            return self._user_service.delete_all_users()
        except Exception as e:
            logger.error(f"Error deleting all users: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to delete all users")
