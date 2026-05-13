# Сервис эмбеддингов rubert-mini-frida

Сервис на FastAPI, отдаёт эмбеддинги от модели `sergeyzh/rubert-mini-frida` по HTTP.

## Запуск

```bash
docker compose up --build
```

Сервис поднимется на `http://localhost:6767`. Swagger - `http://localhost:6767/docs`.

## Ручки

### GET /health

Проверка что сервис живой.

Запрос:
```bash
curl http://localhost:6767/health
```

Ответ:
```json
{"status": "ok"}
```

### POST /embed

Принимает текст, возвращает эмбеддинг (312 чисел) и время инференса в миллисекундах.

Запрос:
```bash
curl -X POST http://localhost:6767/embed \
  -H "Content-Type: application/json" \
  -d '{"text": "привет мир"}'
```

Ответ:
```json
{
  "embedding": [0.0123, -0.0456, ..., 0.0789],
  "inference_ms": 42.1
}
```

## Бенчмарк

Сервис должен быть запущен. В другом терминале:

```bash
python bench.py
```

Скрипт шлёт 200 запросов в 10 потоков, выводит задержки P50/P95, RPS и среднее время работы модели, сохраняет 3 графика в `metrics/`.

## Структура репозитория

```
back-rubert/
├── server.py            # FastAPI приложение (модель + /health + /embed)
├── bench.py             # скрипт замера метрик и графиков
├── requirements.txt     # зависимости питона
├── Dockerfile           # образ с сервисом
├── docker-compose.yml   # запуск одной командой
├── report.md            # отчёт по дз: выбор фреймворка и метрик
├── README.md            # этот файл
└── metrics/             # графики после прогона bench.py
    ├── latency.png
    ├── inference.png
    └── inference_vs_total.png
```
