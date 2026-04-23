import uuid
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import NotFoundError, ConflictError
from app.models.account import Account
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.repositories.account_repository import AccountRepository
from app.repositories.transaction_repository import TransactionRepository


class AccountService:
    def __init__(self, db: Session):
        self.db = db
        self.accounts = AccountRepository(db)
        self.transactions = TransactionRepository(db)

    def get_my_account(self, user_id: int) -> Account:
        account = self.accounts.get_by_user_id(user_id)
        if account is None:
            raise NotFoundError("Account not found")
        return account

    def deposit(
        self,
        user_id: int,
        amount: Decimal,
        description: str | None,
        reference_id: str | None,
    ) -> Transaction:
        """
        Carga saldo simulado. Atómico:
        bloquea la cuenta con SELECT FOR UPDATE, crea Transaction COMPLETED,
        suma al balance. Todo commit o todo rollback.
        """
        # Idempotencia: si ya existe una transacción con ese reference_id, la devolvemos
        ref_id = reference_id or str(uuid.uuid4())
        existing = self.transactions.get_by_reference_id(ref_id)
        if existing:
            return existing

        # Lock pesimista sobre la cuenta del usuario
        account = (
            self.db.query(Account)
            .filter(Account.user_id == user_id)
            .with_for_update()
            .first()
        )
        if account is None:
            raise NotFoundError("Account not found")

        tx = Transaction(
            from_account_id=None,  # depósito: no hay cuenta de origen
            to_account_id=account.id,
            amount=amount,
            type=TransactionType.DEPOSIT,
            status=TransactionStatus.COMPLETED,
            reference_id=ref_id,
            description=description,
        )
        self.transactions.add(tx)

        account.balance = account.balance + amount

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            # Si dos requests llegaron simultáneos con el mismo reference_id,
            # uno gana el insert y el otro recibe conflicto. Devolvemos el existente.
            existing = self.transactions.get_by_reference_id(ref_id)
            if existing:
                return existing
            raise ConflictError("Duplicate reference_id")

        self.db.refresh(tx)
        self.db.refresh(account)
        return tx