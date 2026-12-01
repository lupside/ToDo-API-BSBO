from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from auth_utils import decode_access_token
from database import get_async_session
from models import Task, User, UserRole

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/v3/auth/login')


async def get_current_user(token: str = Depends(oauth2_scheme),
                           db: AsyncSession = Depends(get_async_session)) -> User:
    error = HTTPException(401, 'Не удалось проверить учетные данные', headers={'WWW-Authenticate': 'Bearer'})
    payload = decode_access_token(token)
    if payload is None:
        raise error
    subject = payload.get('sub')
    try:
        user_id = int(subject)
        if not isinstance(subject, str) or not 0 < user_id <= 2147483647:
            raise ValueError
    except (TypeError, ValueError):
        raise error
    user = await db.get(User, user_id)
    if user is None:
        raise error
    return user


async def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(403, 'Недостаточно прав доступа')
    return current_user


def scope_tasks(statement, current_user: User):
    if current_user.role != UserRole.ADMIN:
        statement = statement.where(Task.user_id == current_user.id)
    return statement
