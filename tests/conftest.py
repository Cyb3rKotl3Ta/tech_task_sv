import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from src.database import DatabaseManager
from src.models import Base, User, Address, CreditCard
from src.web.app import app, get_db_session


# Test database URL
TEST_DATABASE_URL = "sqlite:///./test.db"


@pytest.fixture(scope="session")
def test_engine():
    engine = create_engine(TEST_DATABASE_URL, echo=False)
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    # Clean up test database file
    if os.path.exists("./test.db"):
        os.remove("./test.db")


@pytest.fixture(scope="function")
def test_db_session(test_engine):
    # Create clean session for each test with proper cleanup
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    session = SessionLocal()
    try:
        yield session
        session.rollback()  # Rollback any changes
    finally:
        session.close()


@pytest.fixture(scope="function")
def test_client(test_db_session):
    def override_get_db():
        try:
            yield test_db_session
        finally:
            pass

    app.dependency_overrides[get_db_session] = override_get_db

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_user_data():
    return {
        "id": 1,
        "name": "John Doe",
        "username": "johndoe",
        "email": "john@example.com",
        "phone": "123-456-7890",
        "website": "example.com",
        "company": {
            "name": "Acme Corp",
            "catchPhrase": "Quality products",
            "bs": "innovative solutions"
        }
    }


@pytest.fixture
def sample_address_data():
    return {
        "street_name": "Main Street",
        "street_address": "123 Main St",
        "city": "Anytown",
        "state": "California",
        "state_abbr": "CA",
        "country": "United States",
        "country_code": "US",
        "zip_code": "12345",
        "latitude": "37.7749",
        "longitude": "-122.4194",
        "full_address": "123 Main St, Anytown, CA 12345"
    }


@pytest.fixture
def sample_credit_card_data():
    return {
        "credit_card_number": "1234567890123456",
        "credit_card_type": "Visa"
    }


@pytest.fixture
def test_user(test_db_session):
    # Use unique external_id to avoid conflicts
    import time
    unique_id = int(time.time() * 1000) % 1000000  # Generate unique ID
    user = User(
        external_id=unique_id,
        name="Test User",
        username="testuser",
        email="test@example.com",
        phone="123-456-7890",
        company_name="Test Company"
    )
    test_db_session.add(user)
    test_db_session.flush()  # Use flush instead of commit for better isolation
    return user


@pytest.fixture
def test_address(test_db_session, test_user):
    # Fix: Remove non-existent 'city' field and use proper Address fields
    address = Address(
        user_id=test_user.id,
        street_address="123 Test St",
        state="Test State",
        country="Test Country",
        zip_code="12345",
        latitude=37.7749,
        longitude=-122.4194,
        full_address="123 Test St, Test City, Test State 12345"
    )
    test_db_session.add(address)
    test_db_session.flush()
    return address


@pytest.fixture
def test_credit_card(test_db_session, test_user):
    card = CreditCard(
        user_id=test_user.id,
        credit_card_number="1234567890123456",
        credit_card_type="Visa"
    )
    test_db_session.add(card)
    test_db_session.flush()
    return card
