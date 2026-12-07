import psycopg2

DB = dict(host="localhost", port=5432, dbname="PavelBD",
          user="PavelUser", password="qwert")

DML = """
SET datestyle = 'ISO, MDY';

-- очистка (повторный запуск не задваивает данные)
TRUNCATE fact_sales, dim_customer, dim_seller, dim_pet, dim_pet_type,
    dim_pet_breed, dim_product, dim_product_category, dim_pet_category,
    dim_store, dim_supplier, dim_country RESTART IDENTITY CASCADE;

-- страны из всех четырёх источников
INSERT INTO dim_country (country_name)
SELECT customer_country FROM mock_data WHERE customer_country IS NOT NULL
UNION SELECT seller_country   FROM mock_data WHERE seller_country   IS NOT NULL
UNION SELECT store_country    FROM mock_data WHERE store_country    IS NOT NULL
UNION SELECT supplier_country FROM mock_data WHERE supplier_country IS NOT NULL;

-- питомцы
INSERT INTO dim_pet_type (pet_type)
SELECT DISTINCT customer_pet_type FROM mock_data WHERE customer_pet_type IS NOT NULL;

INSERT INTO dim_pet_breed (pet_breed)
SELECT DISTINCT customer_pet_breed FROM mock_data WHERE customer_pet_breed IS NOT NULL;

INSERT INTO dim_pet (pet_name, pet_type_id, pet_breed_id)
SELECT DISTINCT m.customer_pet_name, t.pet_type_id, b.pet_breed_id
FROM mock_data m
JOIN dim_pet_type  t ON t.pet_type  = m.customer_pet_type
JOIN dim_pet_breed b ON b.pet_breed = m.customer_pet_breed;

-- покупатели
INSERT INTO dim_customer (first_name, last_name, age, email, postal_code, country_id, pet_id)
SELECT DISTINCT ON (m.customer_email)
       m.customer_first_name, m.customer_last_name, m.customer_age::int,
       m.customer_email, NULLIF(m.customer_postal_code, ''),
       c.country_id, p.pet_id
FROM mock_data m
JOIN dim_country   c ON c.country_name = m.customer_country
JOIN dim_pet_type  t ON t.pet_type     = m.customer_pet_type
JOIN dim_pet_breed b ON b.pet_breed    = m.customer_pet_breed
JOIN dim_pet       p ON p.pet_name = m.customer_pet_name
                    AND p.pet_type_id = t.pet_type_id
                    AND p.pet_breed_id = b.pet_breed_id
ORDER BY m.customer_email;

-- продавцы
INSERT INTO dim_seller (first_name, last_name, email, postal_code, country_id)
SELECT DISTINCT ON (m.seller_email)
       m.seller_first_name, m.seller_last_name, m.seller_email,
       NULLIF(m.seller_postal_code, ''), c.country_id
FROM mock_data m
JOIN dim_country c ON c.country_name = m.seller_country
ORDER BY m.seller_email;

-- категории и товары
INSERT INTO dim_product_category (category_name)
SELECT DISTINCT product_category FROM mock_data WHERE product_category IS NOT NULL;

INSERT INTO dim_pet_category (category_name)
SELECT DISTINCT pet_category FROM mock_data WHERE pet_category IS NOT NULL;

INSERT INTO dim_product (product_name, product_category_id, pet_category_id, price,
    stock_quantity, weight, color, size, brand, material, description,
    rating, reviews, release_date, expiry_date)
SELECT DISTINCT m.product_name, pc.product_category_id, pec.pet_category_id,
       m.product_price::numeric(10,2), m.product_quantity::int,
       m.product_weight::numeric(10,2), m.product_color, m.product_size,
       m.product_brand, m.product_material, m.product_description,
       m.product_rating::numeric(3,1), m.product_reviews::int,
       m.product_release_date::date, m.product_expiry_date::date
FROM mock_data m
JOIN dim_product_category pc  ON pc.category_name  = m.product_category
JOIN dim_pet_category     pec ON pec.category_name = m.pet_category;

-- магазины
INSERT INTO dim_store (store_name, location, city, state, country_id, phone, email)
SELECT DISTINCT ON (m.store_email)
       m.store_name, m.store_location, m.store_city,
       NULLIF(m.store_state, ''), c.country_id, m.store_phone, m.store_email
FROM mock_data m
JOIN dim_country c ON c.country_name = m.store_country
ORDER BY m.store_email;

-- поставщики
INSERT INTO dim_supplier (supplier_name, contact, email, phone, address, city, country_id)
SELECT DISTINCT ON (m.supplier_email)
       m.supplier_name, m.supplier_contact, m.supplier_email, m.supplier_phone,
       m.supplier_address, m.supplier_city, c.country_id
FROM mock_data m
JOIN dim_country c ON c.country_name = m.supplier_country
ORDER BY m.supplier_email;

-- факты
INSERT INTO fact_sales (sale_date, customer_id, seller_id, product_id,
                        store_id, supplier_id, quantity, total_price)
SELECT m.sale_date::date, cu.customer_id, se.seller_id, p.product_id,
       st.store_id, su.supplier_id, m.sale_quantity::int,
       m.sale_total_price::numeric(12,2)
FROM mock_data m
JOIN dim_customer cu ON cu.email = m.customer_email
JOIN dim_seller   se ON se.email = m.seller_email
JOIN dim_store    st ON st.email = m.store_email
JOIN dim_supplier su ON su.email = m.supplier_email
JOIN dim_product_category pc  ON pc.category_name  = m.product_category
JOIN dim_pet_category     pec ON pec.category_name = m.pet_category
JOIN dim_product p
  ON  p.product_name IS NOT DISTINCT FROM m.product_name
  AND p.product_category_id = pc.product_category_id
  AND p.pet_category_id     = pec.pet_category_id
  AND p.price          IS NOT DISTINCT FROM m.product_price::numeric(10,2)
  AND p.stock_quantity IS NOT DISTINCT FROM m.product_quantity::int
  AND p.weight         IS NOT DISTINCT FROM m.product_weight::numeric(10,2)
  AND p.color          IS NOT DISTINCT FROM m.product_color
  AND p.size           IS NOT DISTINCT FROM m.product_size
  AND p.brand          IS NOT DISTINCT FROM m.product_brand
  AND p.material       IS NOT DISTINCT FROM m.product_material
  AND p.description    IS NOT DISTINCT FROM m.product_description
  AND p.rating         IS NOT DISTINCT FROM m.product_rating::numeric(3,1)
  AND p.reviews        IS NOT DISTINCT FROM m.product_reviews::int
  AND p.release_date   IS NOT DISTINCT FROM m.product_release_date::date
  AND p.expiry_date    IS NOT DISTINCT FROM m.product_expiry_date::date;
"""

TABLES = ["dim_country", "dim_pet_type", "dim_pet_breed", "dim_pet",
          "dim_customer", "dim_seller", "dim_product_category",
          "dim_pet_category", "dim_product", "dim_store", "dim_supplier",
          "fact_sales"]

conn = psycopg2.connect(**DB)
cur = conn.cursor()
cur.execute(DML)
conn.commit()

for t in TABLES:
    cur.execute(f"SELECT count(*) FROM {t}")
    print(f"{t:22} {cur.fetchone()[0]}")

conn.close()