from datetime import datetime
from decimal import Decimal
from enum import Enum as PyEnum
from sqlalchemy import String, DateTime, Numeric, ForeignKey, Enum, Index, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class TransactionType(str, PyEnum):
    DEPOSIT = "DEPOSIT"
    TRANSFER = "TRANSFER"
    SPLIT = "SPLIT"


class TransactionStatus(str, PyEnum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    REVERSED = "REVERSED"


class Transaction(Base):
    __tablename__ = "transactions"
    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_transaction_amount_positive"),
        Index("ix_transactions_from_account", "from_account_id"),
        Index("ix_transactions_to_account", "to_account_id"),
        Index("ix_transactions_reference_id", "reference_id", unique=True),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    # Para DEPOSIT: from_account_id es NULL (la plata entra "de la nada" simulada)
    # Para TRANSFER/SPLIT: ambas cuentas están presentes
    from_account_id: Mapped[int | None] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    to_account_id: Mapped[int | None] = mapped_column(ForeignKey("accounts.id"), nullable=True)

    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    type: Mapped[TransactionType] = mapped_column(Enum(TransactionType, name="transaction_type"), nullable=False)
    status: Mapped[TransactionStatus] = mapped_column(
        Enum(TransactionStatus, name="transaction_status"),
        default=TransactionStatus.PENDING,
        nullable=False,
    )

    # Idempotency key: si el cliente reenvía el mismo request, no duplicamos la transacción
    reference_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)

    description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    from_account = relationship("Account", foreign_keys=[from_account_id])
    to_account = relationship("Account", foreign_keys=[to_account_id])