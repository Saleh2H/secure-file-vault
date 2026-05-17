from datetime import datetime

from sqlmodel import Field, SQLModel


class UserCreate(SQLModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class UserRead(SQLModel):
    id: int
    email: str
    created_at: datetime
    is_active: bool


class LoginRequest(SQLModel):
    email: str
    password: str


class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(SQLModel):
    email: str | None = None
