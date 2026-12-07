## Что нужно для запуска

- Docker.
- Python 3.10+ (проверено на 3.13).
- Свободные порты `5432` (PostgreSQL) и `8080` (WhoDB, веб-клиент к БД).

Параметры подключения к БД (заданы в `docker-compose.yaml` и в скриптах):

| Параметр | Значение |
|---|---|
| host | `localhost` (из WhoDB: `postgres`) |
| port | `5432` |
| database | `PavelBD` |
| user | `PavelUser` |
| password | `qwert` |

## Запуск

Все команды выполняются из корня проекта (папки, где лежит `docker-compose.yaml`):
`load_data.py` ищет CSV по относительному пути `data/`.

**1. Запустить PostgreSQL и WhoDB**

```bash
docker compose up -d
```

**2. Выполнить скрипты по порядку**

```bash
python scripts/load_data.py      # загрузка 10 CSV в таблицу mock_data (10000 строк)
python scripts/analyze.py        # анализ исходных данных: уникальные и пустые значения по колонкам
python scripts/create_tables.py  # DDL: создание таблиц фактов и измерений
python scripts/fill_tables.py    # DML: заполнение таблиц, в конце выводится число строк в каждой
```