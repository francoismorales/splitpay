import uuid
from decimal import Decimal
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import (
    NotFoundError,
    ValidationError,
    InsufficientFundsError,
    ConflictError,
)
from app.models.account import Account
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.repositories.account_repository import AccountRepository
from app.repositories.transaction_repository import TransactionRepository


class TransactionService:
    def __init__(self, db: Session):
        self.db = db
        self.accounts = AccountRepository(db)
        self.transactions = TransactionRepository(db)

    def transfer(
        self,
        from_user_id: int,
        to_account_number: str,
        amount: Decimal,
        description: str | None,
        reference_id: str | None,
    ) -> Transaction:
        """
        Transferencia atómica entre dos cuentas.

        Invariantes que preserva:
        - amount > 0 (validado por el schema y por CheckConstraint en DB)
        - from != to
        - from.balance >= amount (validado antes de mover; CheckConstraint en DB
          como última defensa)
        - Idempotencia por reference_id: reintentos no duplican la transferencia
        - Locks tomados en orden ascendente por id para evitar deadlocks
        - Todo commit o todo rollback
        """
        # --- Idempotencia temprana ---
        ref_id = reference_id or str(uuid.uuid4())
        existing = self.transactions.get_by_reference_id(ref_id)
        if existing:
            return existing

        # --- Resolución de cuentas (sin locks todavía, solo para identificar ids) ---
        from_account = self.accounts.get_by_user_id(from_user_id)
        if from_account is None:
            raise NotFoundError("Source account not found")

        to_account = self.accounts.get_by_account_number(to_account_number)
        if to_account is None:
            raise NotFoundError("Destination account not found")

        if from_account.id == to_account.id:
            raise ValidationError("Cannot transfer to the same account")

        # --- Lock pesimista sobre ambas cuentas en orden estable ---
        locked_accounts = self.accounts.get_for_update_by_ids(
            [from_account.id, to_account.id]
        )
        # Reasignamos las referencias a las instancias lockeadas
        locked_map = {a.id: a for a in locked_accounts}
        from_account = locked_map[from_account.id]
        to_account = locked_map[to_account.id]

        # --- Validación de saldo (después del lock, con datos frescos) ---
        if from_account.balance < amount:
            raise InsufficientFundsError("Insufficient funds")

        # --- Aplicar movimientos ---
        from_account.balance = from_account.balance - amount
        to_account.balance = to_account.balance + amount

        tx = Transaction(
            from_account_id=from_account.id,
            to_account_id=to_account.id,
            amount=amount,
            type=TransactionType.TRANSFER,
            status=TransactionStatus.COMPLETED,
            reference_id=ref_id,
            description=description,
        )
        self.transactions.add(tx)

        # --- Commit ---
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            # Dos requests simultáneos con el mismo reference_id: uno inserta,
            # el otro recibe IntegrityError. Devolvemos la transacción ganadora.
            existing = self.transactions.get_by_reference_id(ref_id)
            if existing:
                return existing
            raise ConflictError("Could not complete transfer due to concurrent conflict")

        self.db.refresh(tx)
        return tx

    def list_for_user(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Transaction], int]:
        account = self.accounts.get_by_user_id(user_id)
        if account is None:
            raise NotFoundError("Account not found")

        return self.transactions.list_by_account(
            account_id=account.id,
            page=page,
            page_size=page_size,
        )

    def get_for_user(self, user_id: int, transaction_id: int) -> Transaction:
        account = self.accounts.get_by_user_id(user_id)
        if account is None:
            raise NotFoundError("Account not found")

        tx = self.transactions.get(transaction_id)
        if tx is None:
            raise NotFoundError("Transaction not found")

        # Autorización: el usuario solo puede ver transacciones donde su cuenta aparezca
        if tx.from_account_id != account.id and tx.to_account_id != account.id:
            raise NotFoundError("Transaction not found")  # No revelamos existencia

        return tx