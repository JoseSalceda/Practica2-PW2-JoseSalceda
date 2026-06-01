from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import Password, Username


class LoginRequest(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class RegisterRequest(BaseModel):
    username: Username
    password: Password

    model_config = ConfigDict(extra="forbid")


class TokenResponse(BaseModel):
    token: str
