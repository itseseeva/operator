# Mini-CRM: Система распределения лидов между операторами

Веб-сервис на FastAPI для автоматического распределения обращений лидов между операторами с учетом источников, весов (компетенций) и лимитов нагрузки.

## Технологический стек

- **Python 3.8+**, **FastAPI**, **SQLAlchemy**, **SQLite**, **Pydantic**
- **pytest** для тестирования, **Docker** для контейнеризации

## Быстрый старт

### Установка и запуск

```bash
# Установка зависимостей
pip install -r requirements.txt
# При ошибках компиляции на Windows:
pip install --only-binary :all: -r requirements.txt

# Запуск сервера
uvicorn main:app --reload
```

API доступен на `http://localhost:8000`, документация: `http://localhost:8000/docs`

### Docker

```bash
# Запуск с docker-compose
docker-compose up -d --build

# Просмотр логов
docker-compose logs -f
```

## Модель данных

### Основные сущности

- **Operator** - оператор (активность, лимит нагрузки `max_load`)
- **Source** - источник/бот, из которого приходят обращения
- **SourceOperatorWeight** - связь источника и оператора с весом для распределения
- **Lead** - лид (идентификация по `external_id`, `phone`, `email`)
- **Contact** - обращение лида из источника, назначенное оператору

### Алгоритм распределения

1. **Определение лида**: поиск по приоритету `external_id` → `phone` → `email`, иначе создание нового
2. **Фильтрация операторов**: активные + не превысившие лимит нагрузки
3. **Выбор оператора**: вероятностный выбор на основе весов (вес оператора / сумма весов)
4. **Создание обращения**: если оператор не найден, обращение создается без оператора (`operator_id = NULL`)

**Нагрузка оператора** = количество активных обращений (`status = 'active'`)

## API Эндпоинты

### Операторы
- `POST /api/operators/` - создать оператора
- `GET /api/operators/` - список операторов
- `PATCH /api/operators/{id}` - обновить (активность, лимит)
- `DELETE /api/operators/{id}` - удалить

### Источники и веса
- `POST /api/sources/` - создать источник
- `POST /api/sources/{id}/operators` - добавить оператора с весом
- `GET /api/sources/{id}/operators` - список операторов источника
- `PATCH /api/sources/{id}/operators/{operator_id}` - изменить вес

### Обращения (основной эндпоинт)
- `POST /api/contacts/` - создать обращение (автоматически находит/создает лида и назначает оператора)
- `GET /api/contacts/` - список обращений
- `PATCH /api/contacts/{id}/status?status={status}` - обновить статус

### Просмотр
- `GET /api/leads/` - список лидов
- `GET /api/leads/{id}` - лид со всеми обращениями
- `GET /api/statistics/distribution` - статистика распределения
- `GET /api/statistics/operators/{id}/load` - нагрузка оператора

## Примеры использования

```bash
# 1. Создать операторов
curl -X POST "http://localhost:8000/api/operators/" \
  -H "Content-Type: application/json" \
  -d '{"name": "Иван", "email": "ivan@example.com", "max_load": 10}'

# 2. Создать источник
curl -X POST "http://localhost:8000/api/sources/" \
  -d '{"name": "Telegram Bot"}'

# 3. Назначить оператора на источник с весом
curl -X POST "http://localhost:8000/api/sources/1/operators" \
  -d '{"operator_id": 1, "weight": 10}'

# 4. Зарегистрировать обращение (автоматически выберет оператора)
curl -X POST "http://localhost:8000/api/contacts/" \
  -d '{"source_id": 1, "phone": "+79991234567", "name": "Алексей", "message": "Вопрос"}'
```

## Тестирование

```bash
# Все тесты
python -m pytest

# С подробным выводом
python -m pytest -v

# Конкретный файл
python -m pytest tests/test_api_operators.py
```

**40 тестов** покрывают логику распределения, сервисы и все API эндпоинты.

## Структура проекта

```
.
├── main.py              # Точка входа
├── app/
│   ├── models.py        # Модели БД
│   ├── schemas.py       # Pydantic схемы
│   ├── database.py      # Подключение к БД
│   ├── distribution.py  # Логика распределения
│   ├── services.py      # Поиск/создание лидов
│   └── routers/         # API эндпоинты
├── tests/               # Тесты
├── Dockerfile
└── docker-compose.yml
```

## Особенности

- Автоматическое распределение с учетом весов и лимитов
- Идентификация лидов по нескольким критериям
- Обращения без оператора не теряются (создаются с `operator_id = NULL`)
- In-memory БД для тестов, файловая SQLite для продакшена
- Полное покрытие тестами
