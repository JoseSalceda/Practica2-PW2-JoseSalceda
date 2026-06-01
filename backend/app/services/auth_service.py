from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import RegisterRequest


class AuthService:
    def __init__(self, db: Session):
        self.users = UserRepository(db)
        self.db = db

    def login(self, username: str, password: str) -> str:
        user = self.users.get_by_username(username)
        if not user or not verify_password(password, user.password_hash):
            raise UnauthorizedError("Credenciales invalidas")

        return create_access_token(
            {"id": str(user.id), "username": user.username, "role": user.role}
        )

    def register(self, data: RegisterRequest) -> User:
        if self.users.get_by_username(data.username):
            raise ConflictError("El usuario ya existe")

        user = self.users.create(
            User(
                username=data.username,
                password_hash=hash_password(data.password),
                role="user",
            )
        )
        self.db.commit()
        return user
