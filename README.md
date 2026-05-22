# Task and Chat API

FastAPI-приложение для управления задачами и WebSocket-комнатами.

## Локальный запуск

```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn app.main:app --reload
```

После запуска API будет доступно по адресу `http://127.0.0.1:8000`.

## Тесты

```bash
pytest
```

## Docker

```bash
docker compose up --build
```

## Полезные маршруты

- `GET /health` - проверка состояния приложения.
- `POST /tasks` - создание задачи.
- `GET /tasks` - список задач текущего пользователя.
- `GET /users/me` - текущий пользователь.
- `GET /admin/stats` - статистика по задачам.
- `GET /ws/rooms/{room_id}?username=alice` - WebSocket-комната.
