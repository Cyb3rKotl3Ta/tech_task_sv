from abc import ABC, abstractmethod
from typing import List, Dict, Any


class IAPIClient(ABC):
    @abstractmethod
    def fetch_users(self, quantity: int = 10) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def fetch_addresses(self, quantity: int = 10) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def fetch_credit_cards(self, quantity: int = 10) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def fetch_single_user(self) -> Dict[str, Any]:
        pass

    @abstractmethod
    def fetch_single_address(self) -> Dict[str, Any]:
        pass

    @abstractmethod
    def fetch_single_credit_card(self) -> Dict[str, Any]:
        pass
