from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, model_validator
from app.models.transaction import TransactionType, TransactionStatus


class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    from_account_id: int | None
    to_account_id: int | None
    amount: Decimal
    type: TransactionType
    status: TransactionStatus
    reference_id: str
    description: str | None
    created_at: datetime


class TransferRequest(BaseModel):
    """
    Una transferencia se hace hacia un account_number (lo que el usuario conoce),
    no hacia un id interno. Esto desacopla la API del detalle de implementación.
    """
    to_account_number: str = Field(min_length=10, max_length=20)
    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    description: str | None = Field(default=None, max_length=255)


class TransactionListResponse(BaseModel):
    items: list[TransactionResponse]
    total: int
    page: int
    page_size: int