import logging
import random
from typing import List, Dict, Any

from .base import BaseAPIClient

logger = logging.getLogger(__name__)


class FakerAPIClient(BaseAPIClient):
    def __init__(self, base_url: str, timeout: int = 30):
        super().__init__(base_url, timeout)
        logger.info(f"FakerAPIClient initialized with base URL: {base_url}")

    def fetch_users(self, quantity: int = 10) -> List[Dict[str, Any]]:
        logger.info(f"Fetching {quantity} users from FakerAPI")
        try:
            response = self._get("/users", params={"_quantity": min(quantity, 1000)})
            users = response.get("data", [])
            logger.info(f"Successfully fetched {len(users)} users from FakerAPI")
            return users
        except Exception as e:
            logger.error(f"Failed to fetch users from FakerAPI: {str(e)}")
            raise

    def fetch_addresses(self, quantity: int = 10) -> List[Dict[str, Any]]:
        logger.info(f"Fetching {quantity} addresses from FakerAPI")
        try:
            response = self._get(
                "/addresses", params={"_quantity": min(quantity, 1000)}
            )
            addresses = response.get("data", [])
            logger.info(
                f"Successfully fetched {len(addresses)} addresses from FakerAPI"
            )
            return addresses
        except Exception as e:
            logger.error(f"Failed to fetch addresses from FakerAPI: {str(e)}")
            raise

    def fetch_credit_cards(self, quantity: int = 10) -> List[Dict[str, Any]]:
        # FakerAPI doesn't have credit card endpoint - generate realistic test data
        logger.info(f"Generating {quantity} fake credit cards")

        credit_card_types = [
            "Visa",
            "Mastercard",
            "American Express",
            "Discover",
            "JCB",
        ]
        credit_cards = []

        for i in range(min(quantity, 1000)):
            card_type = random.choice(credit_card_types)

            # Generate realistic card number based on type
            if card_type == "Visa":
                number = "4" + "".join([str(random.randint(0, 9)) for _ in range(15)])
            elif card_type == "Mastercard":
                number = "5" + "".join([str(random.randint(0, 9)) for _ in range(15)])
            elif card_type == "American Express":
                number = (
                    "3"
                    + str(random.choice([4, 7]))
                    + "".join([str(random.randint(0, 9)) for _ in range(13)])
                )
            elif card_type == "Discover":
                number = "6" + "".join([str(random.randint(0, 9)) for _ in range(15)])
            else:  # JCB
                number = "35" + "".join([str(random.randint(0, 9)) for _ in range(14)])

            credit_card = {
                "id": i + 1,
                "type": card_type,
                "number": number,
                "cvv": str(random.randint(100, 999)),
                "expirationDate": f"{random.randint(1, 12):02d}/{random.randint(25, 35)}",
            }
            credit_cards.append(credit_card)

        logger.info(f"Successfully generated {len(credit_cards)} fake credit cards")
        return credit_cards

    def fetch_single_user(self) -> Dict[str, Any]:
        users = self.fetch_users(quantity=1)
        return users[0] if users else {}

    def fetch_single_address(self) -> Dict[str, Any]:
        addresses = self.fetch_addresses(quantity=1)
        return addresses[0] if addresses else {}

    def fetch_single_credit_card(self) -> Dict[str, Any]:
        cards = self.fetch_credit_cards(quantity=1)
        return cards[0] if cards else {}
