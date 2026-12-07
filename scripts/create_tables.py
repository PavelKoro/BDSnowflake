import psycopg2

DB = dict(host="localhost", port=5432, dbname="PavelBD",
          user="PavelUser", password="qwert")

DDL = """
-- удаляем в обратном порядке зависимостей (mock_data не трогаем)
DROP TABLE IF EXISTS fact_sales, dim_customer, dim_seller, dim_pet,
    dim_pet_type, dim_pet_breed, dim_product, dim_product_category,
    dim_pet_category, dim_store, dim_supplier, dim_country CASCADE;

CREATE TABLE dim_country (
    country_id   SERIAL PRIMARY KEY,
    country_name TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_pet_type (
    pet_type_id SERIAL PRIMARY KEY,
    pet_type    TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_pet_breed (
    pet_breed_id SERIAL PRIMARY KEY,
    pet_breed    TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_pet (
    pet_id       SERIAL PRIMARY KEY,
    pet_name     TEXT,
    pet_type_id  INT REFERENCES dim_pet_type(pet_type_id),
    pet_breed_id INT REFERENCES dim_pet_breed(pet_breed_id),
    UNIQUE (pet_name, pet_type_id, pet_breed_id)
);

CREATE TABLE dim_customer (
    customer_id SERIAL PRIMARY KEY,
    first_name  TEXT,
    last_name   TEXT,
    age         INT,
    email       TEXT NOT NULL UNIQUE,
    postal_code TEXT,
    country_id  INT REFERENCES dim_country(country_id),
    pet_id      INT REFERENCES dim_pet(pet_id)
);

CREATE TABLE dim_seller (
    seller_id   SERIAL PRIMARY KEY,
    first_name  TEXT,
    last_name   TEXT,
    email       TEXT NOT NULL UNIQUE,
    postal_code TEXT,
    country_id  INT REFERENCES dim_country(country_id)
);

CREATE TABLE dim_product_category (
    product_category_id SERIAL PRIMARY KEY,
    category_name       TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_pet_category (
    pet_category_id SERIAL PRIMARY KEY,
    category_name   TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_product (
    product_id          SERIAL PRIMARY KEY,
    product_name        TEXT,
    product_category_id INT REFERENCES dim_product_category(product_category_id),
    pet_category_id     INT REFERENCES dim_pet_category(pet_category_id),
    price               NUMERIC(10,2),
    stock_quantity      INT,
    weight              NUMERIC(10,2),
    color               TEXT,
    size                TEXT,
    brand               TEXT,
    material            TEXT,
    description         TEXT,
    rating              NUMERIC(3,1),
    reviews             INT,
    release_date        DATE,
    expiry_date         DATE
);

CREATE TABLE dim_store (
    store_id   SERIAL PRIMARY KEY,
    store_name TEXT,
    location   TEXT,
    city       TEXT,
    state      TEXT,
    country_id INT REFERENCES dim_country(country_id),
    phone      TEXT,
    email      TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_supplier (
    supplier_id   SERIAL PRIMARY KEY,
    supplier_name TEXT,
    contact       TEXT,
    email         TEXT NOT NULL UNIQUE,
    phone         TEXT,
    address       TEXT,
    city          TEXT,
    country_id    INT REFERENCES dim_country(country_id)
);

CREATE TABLE fact_sales (
    sale_id     SERIAL PRIMARY KEY,
    sale_date   DATE,
    customer_id INT REFERENCES dim_customer(customer_id),
    seller_id   INT REFERENCES dim_seller(seller_id),
    product_id  INT REFERENCES dim_product(product_id),
    store_id    INT REFERENCES dim_store(store_id),
    supplier_id INT REFERENCES dim_supplier(supplier_id),
    quantity    INT,
    total_price NUMERIC(12,2)
);
"""

conn = psycopg2.connect(**DB)
cur = conn.cursor()
cur.execute(DDL)
conn.commit()

cur.execute("""SELECT table_name FROM information_schema.tables
               WHERE table_schema = 'public' ORDER BY table_name""")
print("таблицы:", [r[0] for r in cur.fetchall()])

conn.close()