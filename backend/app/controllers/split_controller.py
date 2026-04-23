from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.core.exceptions import (
    NotFoundError, ValidationError, ConflictError, InsufficientFundsError,
)
from app.models.user import User
from app.schemas.split import (
    SplitCreateRequest, SplitRespondRequest,
    SplitResponse,
)
from app.services.split_service import SplitService

router = APIRouter(prefix="/splits", tags=["splits"])


@router.post("", response_model=SplitResponse, status_code=status.HTTP_201_CREATED)
def create_split(
    payload: SplitCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = SplitService(db)
    try:
        split = service.create_split(
            creator_id=current_user.id,
            total_amount=payload.total_amount,
            description=payload.description,
            participant_account_numbers=payload.participant_account_numbers,
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    return SplitResponse.model_validate(split)


@router.get("", response_model=list[SplitResponse])
def list_splits(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = SplitService(db)
    splits = service.list_for_user(current_user.id)
    return [SplitResponse.model_validate(s) for s in splits]


@router.get("/{split_id}", response_model=SplitResponse)
def get_split(
    split_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = SplitService(db)
    try:
        split = service.get_for_user(current_user.id, split_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return SplitResponse.model_validate(split)


@router.post("/{split_id}/respond", response_model=SplitResponse)
def respond_to_split(
    split_id: int,
    payload: SplitRespondRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = SplitService(db)
    try:
        split = service.respond(
            split_id=split_id,
            user_id=current_user.id,
            accept=payload.accept,
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except InsufficientFundsError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))

    return SplitResponse.model_validate(split)