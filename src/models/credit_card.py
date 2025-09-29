from typing import Optional

from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class CreditCard(Base):
    __tablename__ = "credit_cards"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )

    credit_card_number: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    credit_card_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="credit_cards")

    def __repr__(self) -> str:
        # Mask credit card number for security
        masked_number = (
            f"****-****-****-{self.credit_card_number[-4:]}"
            if self.credit_card_number
            else "None"
        )
        return f"<CreditCard(id={self.id}, user_id={self.user_id}, type='{self.credit_card_type}', number='{masked_number}')>"
