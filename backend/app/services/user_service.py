from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.core.security import hash_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate


class UserService:
    def __init__(self, db: Session):
        self.users = UserRepository(db)
        self.db = db

    def list_users(self) -> list[User]:
        return self.users.list()

    def create_user(self, data: UserCreate) -> User:
        if self.users.get_by_username(data.username):
            raise ConflictError("El usuario ya existe")

        user = self.users.create(
            User(
                username=data.username.strip(),
                password_hash=hash_password(data.password),
                role=data.role,
            )
        )
        self.db.commit()
        return user

    def update_user(self, user_id: int, data: UserUpdate, actor: User) -> User:
        target = self._get_user_or_404(user_id)
        is_admin = actor.role == "admin"
        is_self = actor.id == target.id

        if not is_admin and not is_self:
            raise ForbiddenError("Solo admin o el propio usuario")

        update_data = data.model_dump(exclude_unset=True)

        if "role" in update_data:
            if not is_admin:
                raise ForbiddenError("Solo admin puede cambiar roles")

        if "username" in update_data and update_data["username"] is not None:
            update_data["username"] = update_data["username"].strip()
            existing = self.users.get_by_username(update_data["username"])
            if existing and existing.id != target.id:
                raise ConflictError("El usuario ya existe")

        if "password" in update_data and update_data["password"]:
            update_data["password_hash"] = hash_password(update_data.pop("password"))
        else:
            update_data.pop("password", None)

        user = self.users.update(target, update_data)
        self.db.commit()
        return user

    def delete_user(self, user_id: int, actor: User) -> None:
        target = self._get_user_or_404(user_id)
        if actor.id == target.id:
            raise BadRequestError("No puedes eliminar tu propio usuario")
        self.users.delete(target)
        self.db.commit()

    def _get_user_or_404(self, user_id: int) -> User:
        user = self.users.get(user_id)
        if not user:
            raise NotFoundError("Usuario no encontrado")
        return user
