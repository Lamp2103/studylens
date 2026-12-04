"""Schema xác thực người dùng (FR01, FR12)."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import Role


class User(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    display_name: str
    role: Role
    is_synthetic: bool


class LoginRequest(BaseModel):
    username: Annotated[str, Field(min_length=1, max_length=64)]
    password: Annotated[str, Field(min_length=1, max_length=128)]


class LoginResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"]
    expires_in: Annotated[int, Field(ge=1)]
    user: User
