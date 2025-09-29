from abc import ABC, abstractmethod
from typing import List, Dict, Any


class IUserService(ABC):
    @abstractmethod
    def store_users(self, users_data: List[Dict[str, Any]]) -> int:
        pass

    @abstractmethod
    def get_all_user_ids(self) -> List[int]:
        pass

    @abstractmethod
    def get_user_by_id(self, user_id: int):
        pass

    @abstractmethod
    def get_users(self, skip: int = 0, limit: int = 20):
        pass

    @abstractmethod
    def delete_user(self, user_id: int) -> bool:
        pass

    @abstractmethod
    def delete_all_users(self) -> int:
        pass


class IAddressService(ABC):
    @abstractmethod
    def store_addresses_for_user(
        self, user_id: int, addresses_data: List[Dict[str, Any]]
    ) -> int:
        pass

    @abstractmethod
    def get_addresses_by_user_id(self, user_id: int):
        pass

    @abstractmethod
    def delete_addresses_by_user_id(self, user_id: int) -> int:
        pass

    @abstractmethod
    def delete_all_addresses(self) -> int:
        pass


class ICreditCardService(ABC):
    @abstractmethod
    def store_credit_cards_for_user(
        self, user_id: int, cards_data: List[Dict[str, Any]]
    ) -> int:
        pass

    @abstractmethod
    def get_credit_cards_by_user_id(self, user_id: int):
        pass

    @abstractmethod
    def delete_credit_cards_by_user_id(self, user_id: int) -> int:
        pass

    @abstractmethod
    def delete_all_credit_cards(self) -> int:
        pass
