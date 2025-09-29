from typing import Optional

from sqlalchemy import String, Integer, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Address(Base):
    __tablename__ = "addresses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )

    street_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    street_address: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    secondary_address: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    building_number: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    mail_box: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    community: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    zip_code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    zip: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    postcode: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    time_zone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    street_suffix: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    city_suffix: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    city_prefix: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    state: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    state_abbr: Mapped[Optional[str]] = mapped_column(String(5), nullable=True)
    country: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    country_code: Mapped[Optional[str]] = mapped_column(String(5), nullable=True)
    latitude: Mapped[Optional[float]] = mapped_column(Numeric(10, 8), nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Numeric(11, 8), nullable=True)
    full_address: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="addresses")

    def __repr__(self) -> str:
        return f"<Address(id={self.id}, user_id={self.user_id}, full_address='{self.full_address}')>"
