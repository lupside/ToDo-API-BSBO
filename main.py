from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from database import engine, get_async_session, init_db
from routers import admin, auth, stats, tasks
from schemas import TaskResponse
from schemas_auth import UserWithTaskCount
from scheduler import start_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    print('Запуск приложения...')
    print('Инициализация базы данных...')
    await init_db()
    scheduler = start_scheduler()
    print('Приложение готово к работе!')
    try:
        yield
    finally:
        scheduler.shutdown(wait=False)
        await engine.dispose()
        print('Остановка приложения...')


app = FastAPI(title='ToDo лист API',
              description='API для управления задачами с использованием матрицы Эйзенхауэра',
              version='3.0.0', contact={'name': 'Александр Черевко'}, lifespan=lifespan)
app.include_router(tasks.router, prefix='/api/v3')
app.include_router(stats.router, prefix='/api/v3')
app.include_router(auth.router, prefix='/api/v3')
app.include_router(admin.router, prefix='/api/v3')

# Адреса самостоятельных заданий, указанные в методичке с версией v2.
app.add_api_route('/api/v2/tasks/today', tasks.get_tasks_due_today,
                  methods=['GET'], response_model=list[TaskResponse], include_in_schema=False)
app.add_api_route('/api/v2/auth/change-password', auth.change_password,
                  methods=['PATCH'], response_model=dict, include_in_schema=False)
app.add_api_route('/api/v2/admin/users', admin.get_users,
                  methods=['GET'], response_model=list[UserWithTaskCount], include_in_schema=False)


@app.get('/')
async def read_root() -> dict:
    return {'message': 'Task Manager API - Управление задачами по матрице Эйзенхауэра',
            'version': '3.0.0', 'database': 'PostgreSQL (Supabase)', 'docs': '/docs', 'redoc': '/redoc'}


@app.get('/health')
async def health_check(db: AsyncSession = Depends(get_async_session)) -> dict:
    try:
        await db.execute(text('SELECT 1'))
        db_status = 'connected'
    except Exception:
        db_status = 'disconnected'
    return {'status': 'healthy', 'database': db_status}
