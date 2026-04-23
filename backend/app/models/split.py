from datetime import datetime
from decimal import Decimal
from enum import Enum as PyEnum
from sqlalchemy import String, DateTime, Numeric, ForeignKey, Enum, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class SplitStatus(str, PyEnum):
    PENDING = "PENDING"       # Aún hay participantes sin responder
    COMPLETED = "COMPLETED"   # Todos aceptaron
    PARTIAL = "PARTIAL"       # Todos respondieron, pero al menos uno rechazó
    CANCELLED = "CANCELLED"   # El creador canceló (no implementado en esta entrega)


class SplitParticipantStatus(str, PyEnum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"


class Split(Base):
    __tablename__ = "splits"
    __table_args__ = (
        CheckConstraint("total_amount > 0", name="ck_split_total_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    creator_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[SplitStatus] = mapped_column(
        Enum(SplitStatus, name="split_status"),
        default=SplitStatus.PENDING,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    creator = relationship("User")
    participants: Mapped[list["SplitParticipant"]] = relationship(
        back_populates="split",
        cascade="all, delete-orphan",
    )


class SplitParticipant(Base):
    __tablename__ = "split_participants"
    __table_args__ = (
        UniqueConstraint("split_id", "user_id", name="uq_split_participant"),
        CheckConstraint("amount > 0", name="ck_split_participant_amount_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    split_id: Mapped[int] = mapped_column(ForeignKey("splits.id"), nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    status: Mapped[SplitParticipantStatus] = mapped_column(
        Enum(SplitParticipantStatus, name="split_participant_status"),
        default=SplitParticipantStatus.PENDING,
        nullable=False,
    )
    responded_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    transaction_id: Mapped[int | None] = mapped_column(ForeignKey("transactions.id"), nullable=True)

    split: Mapped["Split"] = relationship(back_populates="participants")
    user = relationship("User")
    transaction = relationship("Transaction")