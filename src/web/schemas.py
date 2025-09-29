from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class AddressResponse(BaseModel):
    id: int
    user_id: int
    street_name: Optional[str] = None
    street_address: Optional[str] = None
    secondary_address: Optional[str] = None
    building_number: Optional[str] = None
    mail_box: Optional[str] = None
    community: Optional[str] = None
    zip_code: Optional[str] = None
    zip: Optional[str] = None
    postcode: Optional[str] = None
    time_zone: Optional[str] = None
    street_suffix: Optional[str] = None
    city_suffix: Optional[str] = None
    city_prefix: Optional[str] = None
    state: Optional[str] = None
    state_abbr: Optional[str] = None
    country: Optional[str] = None
    country_code: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    full_address: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CreditCardResponse(BaseModel):
    id: int
    user_id: int
    credit_card_number: Optional[str] = None
    credit_card_type: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserResponse(BaseModel):
    id: int
    external_id: int
    name: str
    username: str
    email: str
    phone: Optional[str] = None
    website: Optional[str] = None
    company_name: Optional[str] = None
    company_catch_phrase: Optional[str] = None
    company_bs: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    addresses: List[AddressResponse] = []
    credit_cards: List[CreditCardResponse] = []

    class Config:
        from_attributes = True


class StatsResponse(BaseModel):
    total_users: int
    total_addresses: int
    total_credit_cards: int
    users_with_addresses: int
    users_with_cards: int
    avg_addresses_per_user: float
    avg_cards_per_user: float


class TaskResponse(BaseModel):
    task_id: str
    message: str
    status: str


class DeleteResponse(BaseModel):
    message: str
    deleted_users: int = 0
    deleted_addresses: int = 0
    deleted_credit_cards: int = 0
