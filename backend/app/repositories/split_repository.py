from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload
from app.models.split import Split, SplitParticipant
from app.repositories.base import BaseRepository


class SplitRepository(BaseRepository[Split]):
    def __init__(self, db: Session):
        super().__init__(Split, db)

    def get_with_participants(self, split_id: int) -> Split | None:
        return (
            self.db.query(Split)
            .options(joinedload(Split.participants))
            .filter(Split.id == split_id)
            .first()
        )

    def list_for_user(self, user_id: int) -> list[Split]:
        """
        Splits donde el usuario es creador o participante.
        """
        return (
            self.db.query(Split)
            .options(joinedload(Split.participants))
            .outerjoin(SplitParticipant, SplitParticipant.split_id == Split.id)
            .filter(
                or_(
                    Split.creator_id == user_id,
                    SplitParticipant.user_id == user_id,
                )
            )
            .order_by(Split.created_at.desc())
            .distinct()
            .all()
        )


class SplitParticipantRepository(BaseRepository[SplitParticipant]):
    def __init__(self, db: Session):
        super().__init__(SplitParticipant, db)

    def get_by_split_and_user(self, split_id: int, user_id: int) -> SplitParticipant | None:
        return (
            self.db.query(SplitParticipant)
            .filter(
                SplitParticipant.split_id == split_id,
                SplitParticipant.user_id == user_id,
            )
            .first()
        )