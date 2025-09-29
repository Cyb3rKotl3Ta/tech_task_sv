import logging
from typing import List, Dict, Any

from sqlalchemy.orm import Session

from ..interfaces.repository import IAddressRepository
from ..models import Address
from ..database import db_manager

logger = logging.getLogger(__name__)


class AddressRepository(IAddressRepository):
    def create(self, address_data: Dict[str, Any]) -> Address:
        with db_manager.get_session() as session:
            address = Address(
                user_id=address_data["user_id"],
                street_name=address_data.get("street"),
                street_address=f"{address_data.get('buildingNumber', '')} {address_data.get('street', '')}".strip(),
                secondary_address=None,
                building_number=address_data.get("buildingNumber"),
                mail_box=None,
                community=None,
                zip_code=address_data.get("zipcode"),
                zip=address_data.get("zipcode"),
                postcode=address_data.get("zipcode"),
                time_zone=None,
                street_suffix=None,
                city_suffix=None,
                city_prefix=None,
                state=address_data.get("county"),
                state_abbr=None,
                country=address_data.get("country"),
                country_code=address_data.get("country_code"),
                latitude=float(address_data["latitude"])
                if address_data.get("latitude")
                else None,
                longitude=float(address_data["longitude"])
                if address_data.get("longitude")
                else None,
                full_address=f"{address_data.get('buildingNumber', '')} {address_data.get('street', '')}, {address_data.get('city', '')}, {address_data.get('county', '')} {address_data.get('zipcode', '')}, {address_data.get('country', '')}".strip(),
            )
            session.add(address)
            return address

    def get_by_user_id(self, user_id: int) -> List[Address]:
        with db_manager.get_session() as session:
            return session.query(Address).filter_by(user_id=user_id).all()

    def delete_by_user_id(self, user_id: int) -> int:
        with db_manager.get_session() as session:
            count = session.query(Address).filter_by(user_id=user_id).count()
            session.query(Address).filter_by(user_id=user_id).delete()
            return count

    def delete_all(self) -> int:
        with db_manager.get_session() as session:
            count = session.query(Address).count()
            session.query(Address).delete()
            return count
