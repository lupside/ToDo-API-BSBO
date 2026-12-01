from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_async_session
from models import Task
from schemas import TaskCreate, TaskResponse, TaskUpdate

router = APIRouter(prefix='/tasks', tags=['tasks'])


@router.get('', response_model=List[TaskResponse])
async def get_all_tasks(db: AsyncSession = Depends(get_async_session)):
    return (await db.execute(select(Task).order_by(Task.id))).scalars().all()


@router.get('/quadrant/{quadrant}', response_model=List[TaskResponse])
async def get_tasks_by_quadrant(quadrant: str, db: AsyncSession = Depends(get_async_session)):
    if quadrant not in ['Q1', 'Q2', 'Q3', 'Q4']:
        raise HTTPException(400, 'Неверный квадрант. Используйте: Q1, Q2, Q3, Q4')
    return (await db.execute(select(Task).where(Task.quadrant == quadrant).order_by(Task.id))).scalars().all()


@router.get('/search', response_model=List[TaskResponse])
async def search_tasks(q: str = Query(..., min_length=2), db: AsyncSession = Depends(get_async_session)):
    keyword = f'%{q.lower()}%'
    result = await db.execute(select(Task).where(Task.title.ilike(keyword) | Task.description.ilike(keyword)).order_by(Task.id))
    tasks = result.scalars().all()
    if not tasks:
        raise HTTPException(404, 'По данному запросу ничего не найдено')
    return tasks


@router.get('/status/{status}', response_model=List[TaskResponse])
async def get_tasks_by_status(status: str, db: AsyncSession = Depends(get_async_session)):
    if status not in ['completed', 'pending']:
        raise HTTPException(404, 'Недопустимый статус. Используйте: completed или pending')
    return (await db.execute(select(Task).where(Task.completed == (status == 'completed')).order_by(Task.id))).scalars().all()


@router.get('/today', response_model=List[TaskResponse])
async def get_tasks_due_today(db: AsyncSession = Depends(get_async_session)):
    today = datetime.now(timezone.utc).date()
    result = await db.execute(select(Task).where(Task.deadline_at == today).order_by(Task.id))
    return result.scalars().all()


@router.get('/{task_id}', response_model=TaskResponse)
async def get_task_by_id(task_id: int, db: AsyncSession = Depends(get_async_session)):
    task = await db.get(Task, task_id)
    if task is None:
        raise HTTPException(404, 'Задача не найдена')
    return task


@router.post('/', response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate, db: AsyncSession = Depends(get_async_session)):
    new_task = Task(**task.model_dump(), completed=False)
    new_task.update_quadrant()
    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)
    return new_task


@router.put('/{task_id}', response_model=TaskResponse)
async def update_task(task_id: int, task_update: TaskUpdate, db: AsyncSession = Depends(get_async_session)):
    task = await get_task_by_id(task_id, db)
    update_data = task_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)
    task.update_quadrant()
    if 'completed' in update_data:
        task.completed_at = datetime.now(timezone.utc) if task.completed else None
    await db.commit()
    await db.refresh(task)
    return task


@router.delete('/{task_id}', status_code=status.HTTP_200_OK)
async def delete_task(task_id: int, db: AsyncSession = Depends(get_async_session)) -> dict:
    task = await get_task_by_id(task_id, db)
    info = {'id': task.id, 'title': task.title}
    await db.delete(task)
    await db.commit()
    return {'message': 'Задача успешно удалена', **info}


@router.patch('/{task_id}/complete', response_model=TaskResponse)
async def complete_task(task_id: int, db: AsyncSession = Depends(get_async_session)):
    task = await get_task_by_id(task_id, db)
    task.completed = True
    task.completed_at = datetime.now(timezone.utc)
    task.update_quadrant()
    await db.commit()
    await db.refresh(task)
    return task
