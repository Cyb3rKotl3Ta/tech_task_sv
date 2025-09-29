import pytest
import requests
import requests_mock
from unittest.mock import patch

from src.api_clients import FakerAPIClient


class TestFakerAPIClient:
    def test_init(self):
        client = FakerAPIClient("https://fakerapi.it/api/v1", timeout=30)
        assert client.base_url == "https://fakerapi.it/api/v1"
        assert client.timeout == 30

    def test_fetch_users_success(self, requests_mock):
        mock_response = {
            "status": "OK",
            "code": 200,
            "total": 2,
            "data": [
                {
                    "id": 1,
                    "firstname": "John",
                    "lastname": "Doe",
                    "username": "johndoe",
                    "email": "john@example.com",
                    "phone": "123-456-7890",
                    "website": "example.com",
                },
                {
                    "id": 2,
                    "firstname": "Jane",
                    "lastname": "Smith",
                    "username": "janesmith",
                    "email": "jane@example.com",
                    "phone": "098-765-4321",
                    "website": "example2.com",
                },
            ],
        }

        requests_mock.get("https://fakerapi.it/api/v1/users", json=mock_response)

        client = FakerAPIClient("https://fakerapi.it/api/v1")
        users = client.fetch_users(quantity=2)

        assert len(users) == 2
        assert users[0]["firstname"] == "John"
        assert users[1]["firstname"] == "Jane"

    def test_fetch_addresses_success(self, requests_mock):
        mock_response = {
            "status": "OK",
            "code": 200,
            "total": 1,
            "data": [
                {
                    "id": 1,
                    "street": "Main Street",
                    "buildingNumber": "123",
                    "city": "Anytown",
                    "county": "California",
                    "country": "United States",
                    "country_code": "US",
                    "zipcode": "12345",
                    "latitude": 37.7749,
                    "longitude": -122.4194,
                }
            ],
        }

        requests_mock.get("https://fakerapi.it/api/v1/addresses", json=mock_response)

        client = FakerAPIClient("https://fakerapi.it/api/v1")
        addresses = client.fetch_addresses(quantity=1)

        assert len(addresses) == 1
        assert addresses[0]["street"] == "Main Street"
        assert addresses[0]["city"] == "Anytown"

    def test_fetch_credit_cards_success(self, requests_mock):
        # This method generates fake data since FakerAPI doesn't have credit cards endpoint
        client = FakerAPIClient("https://fakerapi.it/api/v1")
        cards = client.fetch_credit_cards(quantity=2)

        assert len(cards) == 2
        # Check that generated data has expected structure
        for card in cards:
            assert "type" in card
            assert "number" in card
            assert card["type"] in [
                "Visa",
                "Mastercard",
                "American Express",
                "Discover",
                "JCB",
            ]
            assert len(card["number"]) >= 13  # Minimum credit card number length

    def test_fetch_single_user_success(self, requests_mock):
        mock_response = {
            "status": "OK",
            "code": 200,
            "total": 1,
            "data": [
                {
                    "id": 1,
                    "firstname": "John",
                    "lastname": "Doe",
                    "username": "johndoe",
                    "email": "john@example.com",
                }
            ],
        }

        requests_mock.get("https://fakerapi.it/api/v1/users", json=mock_response)

        client = FakerAPIClient("https://fakerapi.it/api/v1")
        user = client.fetch_single_user()

        assert user["id"] == 1
        assert user["firstname"] == "John"

    def test_fetch_users_http_error(self, requests_mock):
        requests_mock.get("https://fakerapi.it/api/v1/users", status_code=500)

        client = FakerAPIClient("https://fakerapi.it/api/v1")

        with pytest.raises(requests.RequestException):
            client.fetch_users(quantity=10)

    def test_quantity_limit(self, requests_mock):
        mock_response = {"status": "OK", "code": 200, "total": 1000, "data": []}

        requests_mock.get("https://fakerapi.it/api/v1/users", json=mock_response)

        client = FakerAPIClient("https://fakerapi.it/api/v1")
        client.fetch_users(quantity=2000)  # Should be limited to 1000

        # Check that the request was made with _quantity=1000
        assert requests_mock.last_request.qs["_quantity"] == ["1000"]
