from typing import List
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import Date, case, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_session
from models import Task
from schemas import DeadlineStats, TimingStatsResponse

router = APIRouter(prefix='/stats', tags=['statistics'])


@router.get('/', response_model=dict)
async def get_tasks_stats(db: AsyncSession = Depends(get_async_session)) -> dict:
    quadrants = ['Q1', 'Q2', 'Q3', 'Q4']
    statement = select(
        func.count(Task.id).label('total'),
        *(func.count(case((Task.quadrant == q, 1))).label(q) for q in quadrants),
        func.count(case((Task.completed.is_(True), 1))).label('completed'),
        func.count(case((Task.completed.is_(False), 1))).label('pending'),
    )
    row = (await db.execute(statement)).one()._mapping
    return {'total_tasks': row['total'],
            'by_quadrant': {q: row[q] for q in quadrants},
            'by_status': {s: row[s] for s in ['completed', 'pending']}}


@router.get('/deadlines', response_model=List[DeadlineStats])
async def get_deadline_stats(db: AsyncSession = Depends(get_async_session)):
    result = await db.execute(select(Task).where(Task.completed.is_(False)).order_by(Task.deadline_at, Task.id))
    return result.scalars().all()


@router.get('/timing', response_model=TimingStatsResponse)
async def get_timing_stats(db: AsyncSession = Depends(get_async_session)):
    today = datetime.now(timezone.utc).date()
    completed_date = cast(func.timezone('UTC', Task.completed_at), Date)
    statement = select(
        func.count(case((Task.completed.is_(True) & (completed_date <= Task.deadline_at), 1))).label('completed_on_time'),
        func.count(case((Task.completed.is_(True) & (completed_date > Task.deadline_at), 1))).label('completed_late'),
        func.count(case((Task.completed.is_(False) & (Task.deadline_at >= today), 1))).label('on_plan_pending'),
        func.count(case((Task.completed.is_(False) & (Task.deadline_at < today), 1))).label('overtime_pending'),
    ).select_from(Task)
    return dict((await db.execute(statement)).one()._mapping)
