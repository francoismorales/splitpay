import secrets
from sqlalchemy.orm import Session
from app.core import security
from app.core.exceptions import ConflictError, UnauthorizedError
from app.models.user import User
from app.models.account import Account
from app.repositories.user_repository import UserRepository
from app.repositories.account_repository import AccountRepository
from app.schemas.user import UserRegister, UserLogin


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)
        self.accounts = AccountRepository(db)

    def _generate_account_number(self) -> str:
        """Genera un número único de 10 dígitos. Reintenta si colisiona."""
        for _ in range(10):
            number = "".join(str(secrets.randbelow(10)) for _ in range(10))
            if not self.accounts.exists_account_number(number):
                return number
        raise RuntimeError("Could not generate unique account number")

    def register(self, data: UserRegister) -> tuple[User, Account, str, str]:
        if self.users.get_by_email(data.email):
            raise ConflictError("Email already registered")

        user = User(
            email=data.email,
            password_hash=security.hash_password(data.password),
            full_name=data.full_name,
        )
        self.users.add(user)

        account = Account(
            user_id=user.id,
            account_number=self._generate_account_number(),
        )
        self.accounts.add(account)

        self.db.commit()
        self.db.refresh(user)
        self.db.refresh(account)

        access = security.create_access_token(user.id)
        refresh = security.create_refresh_token(user.id)
        return user, account, access, refresh

    def login(self, data: UserLogin) -> tuple[User, Account, str, str]:
        user = self.users.get_by_email(data.email)
        if not user or not security.verify_password(data.password, user.password_hash):
            raise UnauthorizedError("Invalid credentials")

        account = self.accounts.get_by_user_id(user.id)
        if account is None:
            # Caso borde: user sin cuenta. No debería pasar, pero por robustez.
            raise UnauthorizedError("Account not found for user")

        access = security.create_access_token(user.id)
        refresh = security.create_refresh_token(user.id)
        return user, account, access, refresh