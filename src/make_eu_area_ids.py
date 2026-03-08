import pandas as pd
import psycopg2

EU_COUNTRIES = [
    "Austria","Belgium","Bulgaria","Croatia","Cyprus","Czech Republic",
    "Denmark","Estonia","Finland","France","Germany","Greece","Hungary",
    "Ireland","Italy","Latvia","Lithuania","Luxembourg","Malta",
    "Netherlands","Poland","Portugal","Romania","Slovakia",
    "Slovenia","Spain","Sweden"
]

conn = psycopg2.connect(
    host="localhost",
    port=5433,
    database="musicbrainz",
    user="angelinaholopova"
)

query = """
SELECT area_id AS area_id, name
FROM mbmini.area
WHERE name = ANY(%s)
ORDER BY name;
"""

df = pd.read_sql(query, conn, params=(EU_COUNTRIES,))
conn.close()

print(df)

df[["area_id"]].to_csv("data/clean/eu_area_ids.csv", index=False)

print("Saved data/clean/eu_area_ids.csv")