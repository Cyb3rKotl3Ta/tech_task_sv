"""Test database models."""

import pytest
from sqlalchemy.exc import IntegrityError

from src.models import User, Address, CreditCard


class TestUser:
    """Test User model."""

    def test_create_user(self, test_db_session):
        """Test creating a user."""
        user = User(
            external_id=1, name="John Doe", username="johndoe", email="john@example.com"
        )
        test_db_session.add(user)
        test_db_session.commit()

        assert user.id is not None
        assert user.external_id == 1
        assert user.name == "John Doe"
        assert user.username == "johndoe"
        assert user.email == "john@example.com"
        assert user.created_at is not None

    def test_user_with_company_info(self, test_db_session):
        """Test creating a user with company information."""
        user = User(
            external_id=2,
            name="Jane Smith",
            username="janesmith",
            email="jane@example.com",
            company_name="Acme Corp",
            company_catch_phrase="Quality products",
            company_bs="innovative solutions",
        )
        test_db_session.add(user)
        test_db_session.commit()

        assert user.company_name == "Acme Corp"
        assert user.company_catch_phrase == "Quality products"
        assert user.company_bs == "innovative solutions"

    def test_unique_external_id(self, test_db_session):
        import time

        unique_id = int(time.time() * 1000) % 1000000
        user1 = User(
            external_id=unique_id,
            name="User 1",
            username="user1",
            email="user1@example.com",
        )
        user2 = User(
            external_id=unique_id,
            name="User 2",
            username="user2",
            email="user2@example.com",
        )

        test_db_session.add(user1)
        test_db_session.flush()

        test_db_session.add(user2)
        with pytest.raises(IntegrityError):
            test_db_session.flush()

    def test_user_repr(self, test_user):
        """Test user string representation."""
        repr_str = repr(test_user)
        assert "User(id=" in repr_str
        assert f"external_id={test_user.external_id}" in repr_str
        assert "name='Test User'" in repr_str


class TestAddress:
    """Test Address model."""

    def test_create_address(self, test_db_session, test_user):
        """Test creating an address."""
        address = Address(
            user_id=test_user.id,
            street_address="123 Main St",
            state="CA",
            zip_code="12345",
            country="US",
        )
        test_db_session.add(address)
        test_db_session.commit()

        assert address.id is not None
        assert address.user_id == test_user.id
        assert address.street_address == "123 Main St"
        assert address.created_at is not None

    def test_address_with_coordinates(self, test_db_session, test_user):
        """Test creating an address with coordinates."""
        address = Address(
            user_id=test_user.id,
            street_address="456 Oak Ave",
            latitude=37.7749,
            longitude=-122.4194,
        )
        test_db_session.add(address)
        test_db_session.commit()

        assert float(address.latitude) == 37.7749
        assert float(address.longitude) == -122.4194

    def test_address_relationship(self, test_db_session, test_user):
        """Test address-user relationship."""
        address = Address(user_id=test_user.id, street_address="789 Pine St")
        test_db_session.add(address)
        test_db_session.flush()

        # Test relationship
        assert address.user == test_user
        assert address in test_user.addresses

    def test_address_repr(self, test_address):
        """Test address string representation."""
        repr_str = repr(test_address)
        assert "Address(id=" in repr_str
        assert f"user_id={test_address.user_id}" in repr_str


class TestCreditCard:
    """Test CreditCard model."""

    def test_create_credit_card(self, test_db_session, test_user):
        """Test creating a credit card."""
        card = CreditCard(
            user_id=test_user.id,
            credit_card_number="1234567890123456",
            credit_card_type="Visa",
        )
        test_db_session.add(card)
        test_db_session.commit()

        assert card.id is not None
        assert card.user_id == test_user.id
        assert card.credit_card_number == "1234567890123456"
        assert card.credit_card_type == "Visa"
        assert card.created_at is not None

    def test_credit_card_relationship(self, test_db_session, test_user):
        """Test credit card-user relationship."""
        card = CreditCard(
            user_id=test_user.id,
            credit_card_number="9876543210987654",
            credit_card_type="Mastercard",
        )
        test_db_session.add(card)
        test_db_session.commit()

        # Test relationship
        assert card.user == test_user
        assert card in test_user.credit_cards

    def test_credit_card_repr(self, test_credit_card):
        """Test credit card string representation with masked number."""
        repr_str = repr(test_credit_card)
        assert "CreditCard(id=" in repr_str
        assert f"user_id={test_credit_card.user_id}" in repr_str
        assert "****-****-****-3456" in repr_str  # Last 4 digits of test card
        assert "type='Visa'" in repr_str


class TestRelationships:
    """Test model relationships."""

    def test_user_cascade_delete(self, test_db_session, test_user):
        """Test that deleting a user cascades to addresses and credit cards."""
        # Add address and credit card
        address = Address(user_id=test_user.id, street_address="Test St")
        card = CreditCard(user_id=test_user.id, credit_card_number="1234567890123456")

        test_db_session.add(address)
        test_db_session.add(card)
        test_db_session.commit()

        # Verify they exist
        assert (
            test_db_session.query(Address).filter_by(user_id=test_user.id).count() == 1
        )
        assert (
            test_db_session.query(CreditCard).filter_by(user_id=test_user.id).count()
            == 1
        )

        # Delete user
        test_db_session.delete(test_user)
        test_db_session.commit()

        # Verify cascade deletion
        assert (
            test_db_session.query(Address).filter_by(user_id=test_user.id).count() == 0
        )
        assert (
            test_db_session.query(CreditCard).filter_by(user_id=test_user.id).count()
            == 0
        )
