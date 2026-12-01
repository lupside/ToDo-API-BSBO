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
| GET | /api/v2/tasks/today | Задачи с дедлайном сегодня (UTC) |
| POST | /api/v2/tasks/ | Создание, ответ 201 |
| PUT | /api/v2/tasks/{task_id} | Частичное обновление |
| PATCH | /api/v2/tasks/{task_id}/complete | Завершение |
| DELETE | /api/v2/tasks/{task_id} | Удаление, ответ 200 с ID и названием |
| GET | /api/v2/stats/ | Общая статистика |
| GET | /api/v2/stats/deadlines | Сроки невыполненных задач |
| GET | /api/v2/stats/timing | Счетчики соблюдения сроков |

## Дедлайн

POST принимает `title`, необязательное `description`, `is_important` и необязательную дату
`deadline_at` в формате `YYYY-MM-DD`. PUT изменяет только переданные поля.
`is_urgent` рассчитывается автоматически: до трех календарных дней включительно,
включая сегодня и просроченные сроки. Более трех дней — не срочно.
Расчет ведется по текущей дате UTC. `days_remaining` отрицателен при просрочке.
Без дедлайна задача не срочная, `days_remaining=null`, `status_message="Срок не задан"`.
PUT с `deadline_at=null` снимает срок, отсутствие поля сохраняет прежний срок.
`status_message` заполняется во всех ответах с TaskResponse, включая списки.
Квадрант и срочность при чтении вычисляются заново. Фильтры используют тот же расчет.

## Расписание и статистика

APScheduler 3.10.4 запускается и останавливается вместе с приложением.
Ежедневно в 09:00 Europe/Moscow он пересчитывает сохраненные столбцы
`is_urgent` и `quadrant` только у незавершенных задач. Для учебного запуска
используется один процесс Uvicorn, чтобы не создавать несколько планировщиков.

Общая статистика считается SQL-агрегацией без загрузки всех задач.
`/stats/timing` возвращает `completed_on_time`, `completed_late`, `on_plan_pending`,
`overtime_pending`. Сегодняшний дедлайн еще не просрочен; завершение в день дедлайна
считается своевременным. Задачи без дедлайна и завершенные без даты завершения
не входят в эти четыре счетчика, поскольку срок оценить нельзя.

В существующей БД `deadline_at` должен допускать NULL; при переходе с предыдущей
части выполнено `ALTER TABLE tasks ALTER COLUMN deadline_at DROP NOT NULL`.
Столбец `is_urgent` используется планировщиком. `create_all`
создает новые таблицы, но не изменяет существующую схему.

Автор: Александр Черевко.
