from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.models.user import User


Role = Literal["user", "admin"]
Username = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=3,
        max_length=80,
        pattern=r"^[A-Za-z0-9_.-]+$",
    ),
]
Password = Annotated[str, StringConstraints(min_length=4, max_length=128)]


class UserCreate(BaseModel):
    username: Username
    password: Password
    role: Role = "user"


class UserUpdate(BaseModel):
    username: Username | None = None
    password: Password | None = None
    role: Role | None = None

    @model_validator(mode="before")
    @classmethod
    def reject_explicit_nulls(cls, data):
        if isinstance(data, dict):
            null_fields = [field for field, value in data.items() if value is None]
            if null_fields:
                raise ValueError(f"No se admite null en: {', '.join(null_fields)}")
        return data


class UserOut(BaseModel):
    id: int = Field(serialization_alias="_id")
    username: str
    role: Role

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


def serialize_user(user: User) -> dict:
    data = UserOut.model_validate(user).model_dump(by_alias=True)
    data["_id"] = str(data["_id"])
    return data
