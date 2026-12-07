# BigDataSnowflake
Анализ больших данных, лабораторная работа №1: нормализация данных в модель «снежинка».

Исходные данные (10 файлов `data/mock_data_*.csv` по 1000 строк) загружаются в PostgreSQL в таблицу `mock_data`,
затем преобразуются в таблицу фактов `fact_sales` и 11 таблиц измерений.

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

Ожидаемый вывод `fill_tables.py`:

```
dim_country            230
dim_pet_type           3
dim_pet_breed          3
dim_pet                9321
dim_customer           10000
dim_seller             10000
dim_product_category   3
dim_pet_category       5
dim_product            10000
dim_store              10000
dim_supplier           10000
fact_sales             10000
```

Скрипты можно запускать повторно: `load_data.py` и `create_tables.py` пересоздают таблицы,
`fill_tables.py` очищает их перед заполнением, поэтому данные не задваиваются.

**3. Посмотреть результат**

- В браузере: http://localhost:8080 (WhoDB), тип базы PostgreSQL, host `postgres`, остальное из таблицы выше.
- Или в DBeaver / psql: `psql -h localhost -U PavelUser -d PavelBD`.


## Модель данных (снежинка)

Факт:

- `fact_sales`: дата продажи, количество, сумма и ссылки на покупателя, продавца, товар, магазин и поставщика.

Измерения:

- `dim_customer` → `dim_country`, `dim_pet` → (`dim_pet_type`, `dim_pet_breed`)
- `dim_seller` → `dim_country`
- `dim_product` → `dim_product_category`, `dim_pet_category`
- `dim_store` → `dim_country`
- `dim_supplier` → `dim_country`

Страны, категории товаров и питомцев, типы и породы питомцев вынесены в отдельные справочники.