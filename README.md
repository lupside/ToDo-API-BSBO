# ToDo List API 2.0

API матрицы Эйзенхауэра на FastAPI, SQLAlchemy 2 и PostgreSQL (Supabase).

## Запуск

1. Создать окружение: `python -m venv venv`.
2. Установить зависимости: `venv/Scripts/python -m pip install -r requirements.txt`.
3. В локальном `.env` задать `DATABASE_URL="postgresql+asyncpg://user:password@host:6543/postgres"`.
4. Для новой базы создать таблицы через `venv/Scripts/python test_connection.py`.
5. Запустить `venv/Scripts/uvicorn main:app --reload`.

Swagger: http://127.0.0.1:8000/docs. Пароли в Git не добавляются.

## Эндпоинты

| Метод | Путь | Назначение |
|---|---|---|
| GET | / | Информация об API |
| GET | /health | Проверка соединения с БД |
| GET | /api/v2/tasks | Все задачи |
| GET | /api/v2/tasks/quadrant/{quadrant} | Квадрант Q1–Q4 |
| GET | /api/v2/tasks/search?q=текст | Поиск, минимум два символа |
| GET | /api/v2/tasks/status/{status} | completed или pending |
| GET | /api/v2/tasks/{task_id} | Задача по ID |
| POST | /api/v2/tasks/ | Создание, ответ 201 |
| PUT | /api/v2/tasks/{task_id} | Частичное обновление |
| PATCH | /api/v2/tasks/{task_id}/complete | Завершение |
| DELETE | /api/v2/tasks/{task_id} | Удаление, ответ 200 с ID и названием |
| GET | /api/v2/stats/ | Общая статистика |
| GET | /api/v2/stats/deadlines | Сроки невыполненных задач |

## Дедлайн

POST принимает `title`, необязательное `description`, `is_important` и дату
`deadline_at` в формате `YYYY-MM-DD`. PUT изменяет только переданные поля.
`is_urgent` рассчитывается автоматически: до трех календарных дней включительно,
включая сегодня и просроченные сроки. Более трех дней — не срочно.
Расчет ведется по текущей дате UTC. `days_remaining` отрицателен при просрочке.
Квадрант и срочность при чтении вычисляются заново; столбец quadrant сохраняет
значение на момент последней записи. Фильтры и статистика используют текущий расчет.

В существующей БД часть 5 требует добавить `deadline_at DATE NOT NULL`, перенести
старые задачи с заданными сроками. Старый столбец `is_urgent` больше не используется
моделью; его можно удалить отдельно после переноса. `create_all`
создает новые таблицы, но не изменяет существующую схему.

Автор: Александр Черевко.
