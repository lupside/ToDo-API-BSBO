import asyncio
from sqlalchemy import text
from database import engine, init_db
from models import Task


async def test_connection():
    print('Проверка подключения к PostgreSQL через Supabase...')
    try:
        async with engine.begin() as conn:
            result = await conn.execute(text('SELECT 1'))
            print('Подключение успешно!')
            print(f'Результат тестового запроса: {result.scalar()}')

        print('\nСоздание таблиц...')
        await init_db()
        print('\nВСЕ ПРОВЕРКИ ПРОЙДЕНЫ!')
        print('База данных готова к работе.')
    except Exception as error:
        print(f'\nОШИБКА ПОДКЛЮЧЕНИЯ: {error}')
        print('Проверьте DATABASE_URL в .env, интернет и состояние проекта Supabase.')
        raise SystemExit(1) from None
    finally:
        await engine.dispose()


if __name__ == '__main__':
    asyncio.run(test_connection())
