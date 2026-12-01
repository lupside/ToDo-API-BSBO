from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_session
from dependencies import get_current_admin
from models import Task, User
from schemas_auth import UserResponse, UserWithTaskCount

router = APIRouter(prefix='/admin', tags=['administration'])


@router.get('/users', response_model=List[UserWithTaskCount])
async def get_users(current_admin: User = Depends(get_current_admin),
                    db: AsyncSession = Depends(get_async_session)):
    statement = select(User, func.count(Task.id)).outerjoin(Task, Task.user_id == User.id).group_by(User.id).order_by(User.id)
    rows = (await db.execute(statement)).all()
    return [UserWithTaskCount(**UserResponse.model_validate(user).model_dump(), tasks_count=count) for user, count in rows]
