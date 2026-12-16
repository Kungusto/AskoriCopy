# Taskori 2.0

Веб-приложение для расшифровки записей с разделением по голосам. Основа проекта — TranscriptionAI. Готовность функций и план защиты см. в [списке задач](docs/tasks.md).

[Архитектура](docs/architecture.md) · [API v1](docs/api-v1.md) · [Дизайн](docs/design/home.md) · [Для агентов](AGENTS.md)

## Локальный запуск API

Из корня проекта в PowerShell с Python 3.12+ и uv. Для реального распознавания задай AAI_TOKEN в локальном .env. Тестам ключ провайдера не нужен.

```powershell
uv sync
uv run python -m uvicorn src.main:app --workers 1
```

[Swagger](http://127.0.0.1:8000/docs) · [Проверка настроек](http://127.0.0.1:8000/health)

В Swagger нажми Authorize и введи TASKORI_KEY либо значение из data/api/access.key, если ключ создан автоматически. Отправка записи в AssemblyAI платная.

## Проверка без обращений к AssemblyAI

```powershell
uv run python -m unittest discover -s tests -p test_jobs_api.py
```
