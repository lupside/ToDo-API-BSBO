from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select
from database import AsyncSessionLocal
from models import Task
from utils import calculate_urgency, determine_quadrant


async def update_task_urgency():
    print(f'[{datetime.now(timezone.utc).isoformat()}] Автоматический пересчет срочности...', flush=True)
    async with AsyncSessionLocal() as db:
        try:
            tasks = (await db.execute(select(Task).where(Task.completed.is_(False)))).scalars().all()
            updated_count = 0
            for task in tasks:
                urgency = calculate_urgency(task.deadline_at)
                quadrant = determine_quadrant(task.is_important, urgency)
                if task._is_urgent != urgency or task._quadrant != quadrant:
                    task._is_urgent = urgency
                    task._quadrant = quadrant
                    updated_count += 1
            if updated_count:
                await db.commit()
            print(f'Обновлено задач: {updated_count} из {len(tasks)}', flush=True)
            return updated_count
        except Exception:
            await db.rollback()
            raise


def start_scheduler():
    scheduler = AsyncIOScheduler(timezone='Europe/Moscow')
    scheduler.add_job(update_task_urgency, trigger='cron', hour=9, minute=0,
                      id='update_urgency', name='Обновление срочности задач', replace_existing=True)
    scheduler.start()
    print('Планировщик запущен: ежедневно в 09:00 Europe/Moscow', flush=True)
    return scheduler
