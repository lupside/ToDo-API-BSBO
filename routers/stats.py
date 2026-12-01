from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_session
from models import Task
from schemas import DeadlineStats

router = APIRouter(prefix='/stats', tags=['statistics'])


@router.get('/', response_model=dict)
async def get_tasks_stats(db: AsyncSession = Depends(get_async_session)) -> dict:
    tasks = (await db.execute(select(Task))).scalars().all()
    by_quadrant = {q: 0 for q in ['Q1', 'Q2', 'Q3', 'Q4']}
    by_status = {'completed': 0, 'pending': 0}
    for task in tasks:
        by_quadrant[task.quadrant] += 1
        by_status['completed' if task.completed else 'pending'] += 1
    return {'total_tasks': len(tasks), 'by_quadrant': by_quadrant, 'by_status': by_status}


@router.get('/deadlines', response_model=List[DeadlineStats])
async def get_deadline_stats(db: AsyncSession = Depends(get_async_session)):
    result = await db.execute(select(Task).where(Task.completed.is_(False)).order_by(Task.deadline_at, Task.id))
    return result.scalars().all()
