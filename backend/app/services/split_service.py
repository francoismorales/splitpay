import uuid
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_EVEN

from sqlalchemy.orm import Session

from app.core.exceptions import (
    NotFoundError,
    ValidationError,
    ConflictError,
    InsufficientFundsError,
)
from app.models.split import (
    Split,
    SplitParticipant,
    SplitStatus,
    SplitParticipantStatus,
)
from app.models.notification import Notification, NotificationType
from app.repositories.account_repository import AccountRepository
from app.repositories.split_repository import (
    SplitRepository,
    SplitParticipantRepository,
)
from app.repositories.notification_repository import NotificationRepository
from app.services.transaction_service import TransactionService


class SplitService:
    def __init__(self, db: Session):
        self.db = db
        self.accounts = AccountRepository(db)
        self.splits = SplitRepository(db)
        self.participants = SplitParticipantRepository(db)
        self.notifications = NotificationRepository(db)
        self.transactions = TransactionService(db)

    # ---------- Creación ----------

    def create_split(
        self,
        creator_id: int,
        total_amount: Decimal,
        description: str | None,
        participant_account_numbers: list[str],
    ) -> Split:
        """
        Crea un split en estado PENDING con N participantes.
        División en partes iguales; el último participante asume la diferencia de redondeo
        para que el total a pagar = total exacto.
        """
        creator_account = self.accounts.get_by_user_id(creator_id)
        if creator_account is None:
            raise NotFoundError("Creator account not found")

        # Resolver cuentas de participantes
        participant_accounts = []
        for number in participant_account_numbers:
            acc = self.accounts.get_by_account_number(number)
            if acc is None:
                raise NotFoundError(f"Participant account {number} not found")
            if acc.user_id == creator_id:
                raise ValidationError("Creator cannot be a participant of their own split")
            participant_accounts.append(acc)

        # Calcular montos por participante con redondeo controlado
        n = len(participant_accounts)
        base_share = (total_amount / n).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        shares = [base_share] * n
        # El último asume la diferencia para que la suma sea exacta
        shares[-1] = total_amount - sum(shares[:-1])

        if shares[-1] <= 0:
            # Edge case: total muy pequeño dividido entre muchos (p. ej. 0.01 / 3)
            raise ValidationError("Total amount too small to split among participants")

        split = Split(
            creator_id=creator_id,
            total_amount=total_amount,
            description=description,
            status=SplitStatus.PENDING,
        )
        self.splits.add(split)

        # Crear participantes y notificaciones
        for acc, share in zip(participant_accounts, shares):
            participant = SplitParticipant(
                split_id=split.id,
                user_id=acc.user_id,
                amount=share,
                status=SplitParticipantStatus.PENDING,
            )
            self.participants.add(participant)

            notif = Notification(
                user_id=acc.user_id,
                type=NotificationType.SPLIT_REQUEST,
                payload={
                    "split_id": split.id,
                    "amount": str(share),
                    "total_amount": str(total_amount),
                    "description": description,
                    "creator_id": creator_id,
                },
            )
            self.notifications.add(notif)

        self.db.commit()
        # Recargar con participantes hidratados
        return self.splits.get_with_participants(split.id)

    # ---------- Respuesta del participante ----------

    def respond(
        self,
        split_id: int,
        user_id: int,
        accept: bool,
    ) -> Split:
        """
        Un participante acepta o rechaza su parte del split.
        Si acepta: se dispara una transferencia de su cuenta a la del creador.
        Reutilizamos TransactionService.transfer(): todos los locks/idempotencia/
        validaciones de saldo ya están cubiertos allí.
        Idempotente: responder dos veces no tiene efectos adicionales.
        """
        split = self.splits.get_with_participants(split_id)
        if split is None:
            raise NotFoundError("Split not found")

        participant = self.participants.get_by_split_and_user(split_id, user_id)
        if participant is None:
            # El usuario no es participante de este split → 404 para no revelar existencia
            raise NotFoundError("Split not found")

        # Idempotencia: si ya respondió, devolvemos el estado actual
        if participant.status != SplitParticipantStatus.PENDING:
            return split

        creator_account = self.accounts.get_by_user_id(split.creator_id)
        if creator_account is None:
            raise NotFoundError("Creator account no longer exists")

        if accept:
            # Reference id determinista: si hay un retry antes de commit,
            # caemos en la idempotencia interna de TransactionService
            ref_id = f"split:{split.id}:participant:{participant.id}"
            try:
                tx = self.transactions.transfer(
                    from_user_id=user_id,
                    to_account_number=creator_account.account_number,
                    amount=participant.amount,
                    description=f"Split: {split.description or 'No description'}",
                    reference_id=ref_id,
                )
            except InsufficientFundsError:
                # No marcamos ACCEPTED si no se pudo transferir. El participante puede
                # recargar saldo y reintentar.
                raise

            participant.status = SplitParticipantStatus.ACCEPTED
            participant.transaction_id = tx.id
            participant.responded_at = datetime.now(timezone.utc)
        else:
            participant.status = SplitParticipantStatus.REJECTED
            participant.responded_at = datetime.now(timezone.utc)

        # Reevaluar estado del split
        self._maybe_finalize(split)

        self.db.commit()
        return self.splits.get_with_participants(split.id)

    def _maybe_finalize(self, split: Split) -> None:
        """
        Si ya no quedan participantes PENDING, finaliza el split:
        COMPLETED si todos aceptaron, PARTIAL si al menos uno rechazó.
        """
        # Importante: .participants ya fue cargado. Pero como acabamos de modificar
        # un participant en esta sesión, los cambios están reflejados.
        statuses = {p.status for p in split.participants}

        if SplitParticipantStatus.PENDING in statuses:
            return  # Aún quedan por responder

        if SplitParticipantStatus.REJECTED in statuses:
            split.status = SplitStatus.PARTIAL
        else:
            split.status = SplitStatus.COMPLETED

        # Notificar al creador
        notif = Notification(
            user_id=split.creator_id,
            type=NotificationType.SPLIT_COMPLETED,
            payload={
                "split_id": split.id,
                "status": split.status.value,
            },
        )
        self.notifications.add(notif)

    # ---------- Lecturas ----------

    def get_for_user(self, user_id: int, split_id: int) -> Split:
        split = self.splits.get_with_participants(split_id)
        if split is None:
            raise NotFoundError("Split not found")

        is_creator = split.creator_id == user_id
        is_participant = any(p.user_id == user_id for p in split.participants)
        if not (is_creator or is_participant):
            raise NotFoundError("Split not found")  # No revelamos existencia

        return split

    def list_for_user(self, user_id: int) -> list[Split]:
        return self.splits.list_for_user(user_id)