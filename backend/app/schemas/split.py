from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, field_validator
from app.models.split import SplitStatus, SplitParticipantStatus


class SplitCreateRequest(BaseModel):
    total_amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    description: str | None = Field(default=None, max_length=255)
    participant_account_numbers: list[str] = Field(min_length=1, max_length=50)

    @field_validator("participant_account_numbers")
    @classmethod
    def unique_accounts(cls, v: list[str]) -> list[str]:
        if len(v) != len(set(v)):
            raise ValueError("Duplicate account numbers in participants")
        return v


class SplitRespondRequest(BaseModel):
    accept: bool


class SplitParticipantResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    amount: Decimal
    status: SplitParticipantStatus
    responded_at: datetime | None
    transaction_id: int | None


class SplitResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    creator_id: int
    total_amount: Decimal
    description: str | None
    status: SplitStatus
    created_at: datetime
    participants: list[SplitParticipantResponse]