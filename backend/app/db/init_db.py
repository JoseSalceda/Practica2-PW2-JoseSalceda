from pathlib import Path

from app.core.config import settings
from app.core.security import hash_password
from app.db.session import Base, SessionLocal, engine
from app.models.product import Product
from app.models.user import User
from app.repositories.user_repository import UserRepository


def init_db() -> None:
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    seed_users()


def seed_users() -> None:
    db = SessionLocal()
    try:
        users = UserRepository(db)
        if not users.get_by_username("admin"):
            users.create(
                User(
                    username="admin",
                    password_hash=hash_password("admin123"),
                    role="admin",
                )
            )
        if not users.get_by_username("user"):
            users.create(
                User(
                    username="user",
                    password_hash=hash_password("user123"),
                    role="user",
                )
            )
        db.commit()
    finally:
        db.close()
