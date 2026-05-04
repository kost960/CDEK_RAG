# CdekStart Contextual RAG Agent

Сервис чат-бота на **FastAPI + LangGraph**, который консультирует пользователей по правилам международной стажировки `CdekStart` строго по локальной базе знаний из 5 текстовых файлов.

## Что умеет

- Отвечает только на основании файлов из `data/`.
- Поддерживает контекст диалога по `session_id`.
- Задает уточняющий вопрос, если запрос неоднозначен: например, пользователь спрашивает «Какая стипендия?», но не указал страну.
- Не хранит секреты в репозитории.
- Может работать без LLM в детерминированном strict-RAG режиме.
- Опционально может использовать OpenAI или Ollama для переформулирования ответа строго по найденному контексту.

## Структура

```text
.
├── app/
│   ├── agent.py      # LangGraph-граф: контекст -> retrieval -> answer
│   ├── config.py     # настройки через env
│   ├── kb.py         # загрузка базы знаний и строгий retrieval
│   ├── llm.py        # опциональное подключение OpenAI/Ollama
│   ├── main.py       # FastAPI-приложение
│   └── schemas.py    # Pydantic-схемы API
├── data/
│   ├── benefits.txt
│   ├── deadlines.txt
│   ├── france_rules.txt
│   ├── general_info.txt
│   └── germany_rules.txt
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── readme.md
```

## Запуск

1. Запустите проект:

```bash
docker-compose up --build
```

Файл `.env` не обязателен для базового запуска. Его можно создать из `.env.example`, если нужно подключить LLM.

API будет доступно на `http://localhost:8000`.

Swagger UI: `http://localhost:8000/docs`.

## API

### POST `/chat`

Content-Type: `application/json`

```json
{
  "session_id": "user-1",
  "message": "Какая стипендия?"
}
```

Пример ответа, если страна не указана:

```json
{
  "answer": "Уточните, пожалуйста, страну: Германия (Берлин) или Франция (Париж)?",
  "session_id": "user-1",
  "need_clarification": true,
  "sources": []
}
```

Продолжение диалога с тем же `session_id`:

```json
{
  "session_id": "user-1",
  "message": "Германия"
}
```

Затем:

```json
{
  "session_id": "user-1",
  "message": "А какой налог?"
}
```

Бот использует сохраненный контекст страны и ответит по Германии.

## Примеры curl

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id":"demo","message":"Какая стипендия?"}'
```

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id":"demo","message":"Во Франции"}'
```

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id":"demo","message":"Какой рабочий день?"}'
```