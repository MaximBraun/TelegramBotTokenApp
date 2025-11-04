from datetime import datetime, timezone

from sqlalchemy import BigInteger, CheckConstraint, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class TokenToggleLog(Base):
    __tablename__ = "TokenToggleLog"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    application_id: Mapped[str] = mapped_column(String, nullable=False)
    prev_value: Mapped[int | None] = mapped_column(Integer, nullable=True)
    new_value: Mapped[int] = mapped_column(Integer, nullable=False)
    action: Mapped[str] = mapped_column(String(16), nullable=False)
    performed_by_chat_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now(timezone.utc)
    )

    __table_args__ = (
        CheckConstraint("action IN ('disable', 'enable')", name="ck_toggle_action"),
    )
