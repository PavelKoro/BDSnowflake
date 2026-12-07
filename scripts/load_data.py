import csv
import glob
import re
import psycopg2

DB = dict(host="localhost", port=5432, dbname="PavelBD",
          user="PavelUser", password="qwert")

# файлы по порядку номеров: mock_data_1 ... mock_data_10
files = sorted(glob.glob("data/mock_data_*.csv"),
               key=lambda f: int(re.search(r"_(\d+)\.csv$", f).group(1)))

# названия колонок берём из заголовка первого файла
with open(files[0], encoding="utf-8", newline="") as f:
    header = next(csv.reader(f))

columns = ", ".join(f'"{c}" TEXT' for c in header)

conn = psycopg2.connect(**DB)
cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS mock_data")
cur.execute(f"CREATE TABLE mock_data ({columns})")

for path in files:
    with open(path, encoding="utf-8", newline="") as f:
        cur.copy_expert("COPY mock_data FROM STDIN WITH (FORMAT csv, HEADER true)", f)
    print("загружен", path)

conn.commit()

cur.execute("SELECT count(*) FROM mock_data")
print("строк в mock_data:", cur.fetchone()[0])

cur.close()
conn.close()