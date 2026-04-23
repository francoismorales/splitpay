from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.models.transaction import Transaction
from app.repositories.base import BaseRepository


class TransactionRepository(BaseRepository[Transaction]):
    def __init__(self, db: Session):
        super().__init__(Transaction, db)

    def get_by_reference_id(self, reference_id: str) -> Transaction | None:
        return self.db.query(Transaction).filter(Transaction.reference_id == reference_id).first()

    def list_by_account(
        self,
        account_id: int,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Transaction], int]:
        """
        Movimientos donde la cuenta es origen o destino, orden descendente por fecha.
        Devuelve (items, total) para paginación.
        """
        base_query = self.db.query(Transaction).filter(
            or_(
                Transaction.from_account_id == account_id,
                Transaction.to_account_id == account_id,
            )
        )
        total = base_query.count()
        items = (
            base_query
            .order_by(Transaction.created_at.desc(), Transaction.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total