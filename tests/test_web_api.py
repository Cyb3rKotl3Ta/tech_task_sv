"""Test web API endpoints."""

import pytest
from unittest.mock import patch

from src.models import User, Address, CreditCard


class TestWebAPI:
    """Test web API endpoints."""

    def test_dashboard_page(
        self, test_client, test_user, test_address, test_credit_card
    ):
        """Test dashboard page."""
        response = test_client.get("/")
        assert response.status_code == 200
        assert "Dashboard" in response.text
        assert "User Data Management" in response.text

    def test_users_page(self, test_client, test_user):
        """Test users listing page."""
        response = test_client.get("/users")
        assert response.status_code == 200
        assert "Users" in response.text
        assert test_user.name in response.text

    def test_users_page_pagination(self, test_client, test_user):
        """Test users page with pagination."""
        response = test_client.get("/users?page=1")
        assert response.status_code == 200
        assert test_user.name in response.text

    def test_user_detail_page(
        self, test_client, test_user, test_address, test_credit_card
    ):
        """Test user detail page."""
        response = test_client.get(f"/users/{test_user.id}")
        assert response.status_code == 200
        assert test_user.name in response.text
        assert test_user.email in response.text
        assert "Basic Information" in response.text

    def test_user_detail_not_found(self, test_client):
        """Test user detail page for non-existent user."""
        response = test_client.get("/users/999")
        assert response.status_code == 404

    def test_api_stats(self, test_client, test_user, test_address, test_credit_card):
        """Test API stats endpoint."""
        response = test_client.get("/api/stats")
        assert response.status_code == 200

        data = response.json()
        assert "total_users" in data
        assert "total_addresses" in data
        assert "total_credit_cards" in data
        assert data["total_users"] >= 1
        assert data["total_addresses"] >= 1
        assert data["total_credit_cards"] >= 1

    def test_api_users(self, test_client, test_user):
        """Test API users endpoint."""
        response = test_client.get("/api/users")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

        # Find our test user in the response
        test_user_data = next(
            (user for user in data if user["id"] == test_user.id), None
        )
        assert (
            test_user_data is not None
        ), f"Test user {test_user.id} not found in API response"
        assert test_user_data["name"] == test_user.name
        assert test_user_data["email"] == test_user.email
        assert "addresses" in test_user_data
        assert "credit_cards" in test_user_data

    def test_api_users_pagination(self, test_client, test_user):
        """Test API users endpoint with pagination."""
        response = test_client.get("/api/users?skip=0&limit=10")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) <= 10

    def test_api_user_by_id(self, test_client, test_user):
        """Test API single user endpoint."""
        response = test_client.get(f"/api/users/{test_user.id}")
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == test_user.id
        assert data["name"] == test_user.name
        assert data["email"] == test_user.email

    def test_api_user_not_found(self, test_client):
        """Test API single user endpoint for non-existent user."""
        response = test_client.get("/api/users/999")
        assert response.status_code == 404

    def test_api_addresses(self, test_client, test_address):
        """Test API addresses endpoint."""
        response = test_client.get("/api/addresses")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

        # Find our test address in the response
        test_address_data = next(
            (addr for addr in data if addr["id"] == test_address.id), None
        )
        assert (
            test_address_data is not None
        ), f"Test address {test_address.id} not found in API response"
        assert test_address_data["user_id"] == test_address.user_id
        assert test_address_data["street_address"] == test_address.street_address

    def test_api_addresses_filtered_by_user(self, test_client, test_user, test_address):
        """Test API addresses endpoint filtered by user."""
        response = test_client.get(f"/api/addresses?user_id={test_user.id}")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)

        for address in data:
            assert address["user_id"] == test_user.id

    def test_api_credit_cards(self, test_client, test_credit_card):
        """Test API credit cards endpoint."""
        response = test_client.get("/api/credit-cards")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

        # Find our test credit card in the response
        test_card_data = next(
            (card for card in data if card["id"] == test_credit_card.id), None
        )
        assert (
            test_card_data is not None
        ), f"Test credit card {test_credit_card.id} not found in API response"
        assert test_card_data["user_id"] == test_credit_card.user_id
        assert test_card_data["credit_card_type"] == test_credit_card.credit_card_type

    def test_api_credit_cards_filtered_by_user(
        self, test_client, test_user, test_credit_card
    ):
        """Test API credit cards endpoint filtered by user."""
        response = test_client.get(f"/api/credit-cards?user_id={test_user.id}")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)

        for card in data:
            assert card["user_id"] == test_user.id

    def test_api_pagination_parameters(self, test_client):
        """Test API pagination parameters validation."""
        # Test negative skip
        response = test_client.get("/api/users?skip=-1")
        assert response.status_code == 422

        # Test excessive limit
        response = test_client.get("/api/users?limit=1000")
        assert response.status_code == 422

    @patch("src.controllers.user_controller.UserController.get_statistics")
    def test_dashboard_error_handling(self, mock_stats, test_client):
        """Test dashboard error handling."""
        mock_stats.side_effect = Exception("Database error")

        response = test_client.get("/")
        assert response.status_code == 500

    @patch("src.controllers.user_controller.UserController.get_statistics")
    def test_api_stats_error_handling(self, mock_stats, test_client):
        """Test API stats error handling."""
        mock_stats.side_effect = Exception("Database error")

        response = test_client.get("/api/stats")
        assert response.status_code == 500
