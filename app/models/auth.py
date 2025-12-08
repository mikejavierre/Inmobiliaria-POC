from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel


class Role(str, Enum):
    buyer = "comprador"
    admin = "administrador"


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str
    role: Role
    exp: Optional[int] = None


class User(BaseModel):
    username: str
    full_name: str
    role: Role
    disabled: bool = False
    created_at: datetime


class UserInDB(User):
    hashed_password: str
