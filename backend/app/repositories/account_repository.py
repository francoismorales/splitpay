from sqlalchemy.orm import Session
from app.models.account import Account
from app.repositories.base import BaseRepository


class AccountRepository(BaseRepository[Account]):
    def __init__(self, db: Session):
        super().__init__(Account, db)

    def get_by_user_id(self, user_id: int) -> Account | None:
        return self.db.query(Account).filter(Account.user_id == user_id).first()

    def get_by_account_number(self, account_number: str) -> Account | None:
        return self.db.query(Account).filter(Account.account_number == account_number).first()

    def exists_account_number(self, account_number: str) -> bool:
        return self.db.query(Account.id).filter(Account.account_number == account_number).first() is not None

    def get_for_update_by_ids(self, account_ids: list[int]) -> list[Account]:
        """
        Bloquea las cuentas especificadas con SELECT FOR UPDATE y las devuelve
        ordenadas por id para garantizar orden consistente de adquisición de locks
        y evitar deadlocks.
        """
        ordered_ids = sorted(set(account_ids))
        return (
            self.db.query(Account)
            .filter(Account.id.in_(ordered_ids))
            .order_by(Account.id.asc())
            .with_for_update()
            .all()
        )