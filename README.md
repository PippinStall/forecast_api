# Forecast API

Лёгкий сервис на FastAPI для получения прогноза температуры и ветра (источник: MET/yr.no) с web‑интерфейсом и REST API.

## Быстрый запуск (Docker)

1. Убедитесь, что в корне проекта есть: `Dockerfile`, `docker-compose.yml`, `requirements.txt`, `.env`.
2. Соберите и запустите:
```bat
docker build -t forecast_api .
docker compose up --build
```
Сервис будет доступен на http://localhost:8000

## Локальный запуск (Windows)

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Переменные окружения

Примеры (в файле `.env`):
```
USER_AGENT=forecast_api/1.0 (contact@example.com)
DEFAULT_LAT=44.81778
DEFAULT_LON=20.45694
CACHE_TTL_MINUTES=10
LOCAL_TZ=Europe/Belgrade
```
USER_AGENT обязателен для корректной работы MET API.

## Эндпоинты

- Web UI: GET `/` — форма и результаты.
- REST: GET `/weather` — параметры: `hour`, `minute`, `lat`, `lon`.

Пример:
```
GET http://localhost:8000/weather?hour=14&minute=0&lat=44.81778&lon=20.45694
```

Документация OpenAPI: http://localhost:8000/docs

## Структура проекта (ключевые файлы)

- `app/main.py` — точка входа приложения
- `app/core/config.py` — конфигурация/настройки
- `app/services/` — логика работы с API погоды и геокодом
- `app/api/routers/` — web и api роутеры
- `app/templates/`, `app/static/` — шаблоны и статика
- `tests/` — набор автотестов
- `requirements.txt`, `Dockerfile`, `docker-compose.yml`