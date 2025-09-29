from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any

from ..models import User, Address, CreditCard


class IUserRepository(ABC):
    @abstractmethod
    def create(self, user_data: Dict[str, Any]) -> User:
        pass

    @abstractmethod
    def get_by_external_id(self, external_id: int) -> Optional[User]:
        pass

    @abstractmethod
    def get_by_id(self, user_id: int) -> Optional[User]:
        pass

    @abstractmethod
    def get_all_ids(self) -> List[int]:
        pass

    @abstractmethod
    def update(self, user: User, user_data: Dict[str, Any]) -> None:
        pass

    @abstractmethod
    def delete(self, user_id: int) -> bool:
        pass

    @abstractmethod
    def get_all(self, skip: int = 0, limit: int = 20) -> List[User]:
        pass


class IAddressRepository(ABC):
    @abstractmethod
    def create(self, address_data: Dict[str, Any]) -> Address:
        pass

    @abstractmethod
    def get_by_user_id(self, user_id: int) -> List[Address]:
        pass

    @abstractmethod
    def delete_by_user_id(self, user_id: int) -> int:
        pass

    @abstractmethod
    def delete_all(self) -> int:
        pass


class ICreditCardRepository(ABC):
    @abstractmethod
    def create(self, card_data: Dict[str, Any]) -> CreditCard:
        pass

    @abstractmethod
    def get_by_user_id(self, user_id: int) -> List[CreditCard]:
        pass

    @abstractmethod
    def delete_by_user_id(self, user_id: int) -> int:
        pass

    @abstractmethod
    def delete_all(self) -> int:
        pass
