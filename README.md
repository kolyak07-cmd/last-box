
# Last Box API

Сервис резервирования товаров на Python с использованием FastAPI.

## Возможности

- Создание резерва товара.
- Отмена резерва.
- Проверка доступного остатка.
- Защита от повторного использования ID.
- Проверка наличия товара и достаточности остатка.

## Установка

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

## Запуск

```bash
uvicorn app:app --reload
```

Документация API: http://127.0.0.1:8000/docs

## Тестирование

```bash
python -m pytest -v
python -m ruff check .
```

## API

| Метод | Адрес | Назначение |
|---|---|---|
| POST | /reservations | Создать резерв |
| DELETE | /reservations/{reservation_id} | Отменить резерв |
| GET | /state | Получить состояние склада |

## GitHub Actions

Автоматические проверки запускаются при push и pull_request.

Репозиторий: https://github.com/kolyak07-cmd/last-box
