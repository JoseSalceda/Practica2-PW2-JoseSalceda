from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


load_dotenv()


def _split_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    project_name: str = "Folio API - Practica 2"
    api_prefix: str = "/api"
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./data/folio.db")
    jwt_secret: str = os.getenv("JWT_SECRET", "")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    upload_dir: str = os.getenv("UPLOAD_DIR", "uploads")
    max_upload_size_bytes: int = int(os.getenv("MAX_UPLOAD_SIZE_BYTES", "2097152"))
    cors_origins: list[str] = None
    allowed_image_extensions: frozenset[str] = frozenset({".jpg", ".jpeg", ".png", ".webp"})
    allowed_image_content_types: frozenset[str] = frozenset(
        {"image/jpeg", "image/png", "image/webp"}
    )

    def __post_init__(self):
        if not self.jwt_secret:
            raise RuntimeError("JWT_SECRET es obligatorio. Define la variable de entorno o usa .env")

        origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:8080")
        object.__setattr__(self, "cors_origins", _split_csv(origins))

    @property
    def data_dir(self) -> Path:
        if self.database_url.startswith("sqlite:///"):
            db_path = Path(self.database_url.replace("sqlite:///", "", 1))
            return db_path.parent
        return Path("data")


settings = Settings()
