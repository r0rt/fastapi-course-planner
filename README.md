Course Planner API

REST-сервис на **FastAPI** для учебного планирования: курсы, зачисления студентов и подбор оптимального набора курсов под лимит кредитов (задача о **рюкзаке 0/1**).

## Автор

Кузьменко Екатерина Васильевна; kuzmenko.ev@phystech.edu

## Возможности

- **CRUD** по сущностям `Course` и `Enrollment` (связь студент ↔ курс).
- **Аутентификация**: регистрация, вход, JWT Bearer.
- **Защищённый эндпоинт** профиля и бизнес-логики планирования.
- **SQLite**: файл БД создаётся автоматически при первом запуске (путь задаётся переменной `DATABASE_URL`).
- **Тесты**: `pytest` + `TestClient`.

## Запуск локально

```powershell
cd C:\Users\user\fastapi-course-planner
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Документация OpenAPI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

По умолчанию БД: `./data/app.db` (каталог `data` создаётся при старте).

### PostgreSQL (Docker)

```powershell
docker compose up -d
$env:DATABASE_URL = "postgresql+psycopg://planner:planner@127.0.0.1:5432/planner"
uvicorn app.main:app --reload
```

## Переменные окружения


| Переменная                    | Описание          | По умолчанию                              |
| ----------------------------- | ----------------- | ----------------------------------------- |
| `DATABASE_URL`                | URL БД SQLAlchemy | `sqlite:///./data/app.db`                 |
| `SECRET_KEY`                  | Секрет для JWT    | значение для разработки (смените в проде) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Срок жизни токена | `60`                                      |


## Pylint

Файл `pylint.txt` для сдачи получен локально:

```powershell
pylint app > pylint.txt
```

## Тесты

```powershell
pytest -q
```

## Структура БД (3 связанные таблицы)

1. **users** — пользователи (студенты).
2. **courses** — курсы (кредиты, «ценность» по умолчанию для алгоритма).
3. **enrollments** — зачисления (`user_id` → `users`, `course_id` → `courses`).

## Эндпоинт с алгоритмом

`POST /api/v1/plan/optimal-courses` — динамическое программирование для задачи о рюкзаке: при заданном лимите кредитов и списке кандидатов возвращает набор курсов с максимальной суммарной ценностью без превышения лимита.

## Соответствие требованиям задания


| Требование                           | Реализация                                              |
| ------------------------------------ | ------------------------------------------------------- |
| Реляционная БД, ≥3 связанных таблицы | `users`, `courses`, `enrollments`                       |
| CRUD REST                            | `/api/v1/courses`, `/api/v1/enrollments/me/...`         |
| Регистрация / вход / токен           | `/api/v1/auth/register`, `/api/v1/auth/login`, JWT      |
| Защищённый эндпоинт                  | `/api/v1/users/me`, зачисления, планирование            |
| Алгоритмическая бизнес-логика        | `POST /api/v1/plan/optimal-courses` (0/1 knapsack)      |
| Тесты TestClient                     | каталог `tests/`                                        |
| `requirements.txt`                   | в корне                                                 |
| `docker-compose.yml`                 | PostgreSQL для клиент-серверной СУБД                    |
| Git                                  | репозиторий на GitHub, ветка main, история коммитов — по ссылке |


