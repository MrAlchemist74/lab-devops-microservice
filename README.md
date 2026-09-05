# Microservice Lab

Учебный REST API на Python: небольшой список задач с хранением в PostgreSQL. Основное внимание здесь — упаковке приложения в Docker и запуску вместе с базой.

```mermaid
flowchart LR
    Client[Клиент / Postman] --> API[FastAPI · порт 8000]
    API --> DB[(PostgreSQL)]
    DB --> Volume[Том pgdata]
```

## Что сделано

- Docker-образ собирается в два этапа: подготовка зависимостей и окружение приложения.
- API запускается от пользователя `appuser`, без root.
- PostgreSQL проверяется через `pg_isready`; Compose запускает API после готовности базы.
- Данные БД вынесены в именованный том `pgdata`.
- Для контейнеров заданы политики перезапуска `unless-stopped`.
- В репозитории есть [коллекция Postman](postman/MicroserviceLab.postman_collection.json).

**Стек:** Python 3.11, FastAPI, SQLAlchemy, Pydantic, PostgreSQL 16, Docker Compose.

## Запуск

Нужны Git, Docker с запущенным сервером и Docker Compose v2.

```bash
git clone https://github.com/MrAlchemist74/lab-devops-microservice.git
cd lab-devops-microservice
docker compose config --quiet
docker compose up -d --build
docker compose ps
```

Откройте [Swagger](http://localhost:8000/docs) или [проверку API](http://localhost:8000/api/v1/health). Учебные параметры подключения к БД уже указаны в `docker-compose.yml`; `.env` для этого запуска не требуется.

API доступен на порту 8000. PostgreSQL доступен контейнеру API по имени `db`; его порт на хост не опубликован. При старте приложения SQLAlchemy создаёт таблицы.

## Пример запроса

Linux / macOS:

```bash
curl -X POST http://localhost:8000/api/v1/items \
  -H 'Content-Type: application/json' \
  -d '{"title":"Проверить запуск контейнеров","is_done":false}'
```

Windows PowerShell:

```powershell
$body = @{ title = 'Проверить запуск контейнеров'; is_done = $false } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri 'http://localhost:8000/api/v1/items' -ContentType 'application/json; charset=utf-8' -Body ([System.Text.Encoding]::UTF8.GetBytes($body))
```

| Метод и путь | Действие |
|---|---|
| `GET /api/v1/health` | Проверить, отвечает ли API |
| `POST /api/v1/items` | Создать задачу |
| `GET /api/v1/items` | Получить список, параметры `skip` и `limit` |
| `GET /api/v1/items/{id}` | Получить задачу |
| `PATCH /api/v1/items/{id}` | Изменить задачу |
| `DELETE /api/v1/items/{id}` | Удалить задачу |

## Диагностика

```bash
docker compose ps
docker compose logs --tail=100 api
docker compose logs --tail=100 db
docker compose exec db pg_isready -U labuser -d labdb
```

Ответ `{"status":"ok"}` от `/api/v1/health` означает, что API отвечает. Этот маршрут не обращается к PostgreSQL. Для проверки всей цепочки создайте задачу и прочитайте её через API; проверка БД в Compose используется отдельно.

| Симптом | Что проверить |
|---|---|
| Docker недоступен | Запущен ли Docker Desktop/Engine; результат `docker info` |
| API не стартует | Готовность БД и логи контейнера `api` |
| Health отвечает, запросы к задачам падают | Логи API, соединение с PostgreSQL и состояние БД |
| Порт 8000 занят | Другой процесс на хосте или публикацию порта в Compose |

## Остановка и данные

```bash
docker compose down
```

Именованный том `pgdata` сохраняется при такой остановке. После следующего `up -d` приложение использует ту же базу. Добавление `--volumes` удалит том вместе с данными — для обычной остановки этот флаг не нужен.

Проект рассчитан на локальную учебную работу. В нём нет авторизации, миграций БД и настроенного CI/CD; параметры из Compose не предназначены для публичного сервера.
