from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from models import UserRole


def validate_password(value: str) -> str:
    if '\x00' in value:
        raise ValueError('Пароль не должен содержать нулевой символ')
    if len(value.encode('utf-8')) > 72:
        raise ValueError('Пароль должен занимать не более 72 байт UTF-8')
    return value


class UserCreate(BaseModel):
    nickname: str = Field(..., min_length=3, max_length=50)
    email: EmailStr = Field(..., max_length=100)
    password: str = Field(..., min_length=6, max_length=72)
    _password_bytes = field_validator('password')(validate_password)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nickname: str
    email: str
    role: UserRole


class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'


class TokenData(BaseModel):
    user_id: Optional[int] = None
    role: Optional[str] = None


class PasswordChange(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=6, max_length=72)
    _password_bytes = field_validator('new_password')(validate_password)


class UserWithTaskCount(UserResponse):
    tasks_count: int
