import psycopg2

conn = psycopg2.connect(host="localhost", port=5432, dbname="PavelBD",
                        user="PavelUser", password="qwert")
cur = conn.cursor()

cur.execute("""
    SELECT column_name FROM information_schema.columns
    WHERE table_name = 'mock_data' ORDER BY ordinal_position
""")
cols = [r[0] for r in cur.fetchall()]

print(f"{'колонка':35} {'уникальных':>10} {'пустых':>8}")
for c in cols:
    cur.execute(f'''SELECT count(DISTINCT "{c}"),
                           count(*) FILTER (WHERE "{c}" IS NULL OR "{c}" = '')
                    FROM mock_data''')
    d, n = cur.fetchone()
    print(f"{c:35} {d:>10} {n:>8}")

conn.close()