import os
import pandas as pd
import psycopg2

EU_AREA_IDS_PATH = "data/clean/eu_area_ids.csv"
OUT_PATH = "data/clean/eu_artists.csv"

os.makedirs("data/clean", exist_ok=True)

eu_areas = pd.read_csv(EU_AREA_IDS_PATH)["area_id"].astype(int).tolist()

conn = psycopg2.connect(
    host="localhost",
    port=5433,
    database="musicbrainz",
    user="angelinaholopova",
)

query = """
SELECT artist_id, name, area_id
FROM mbmini.artist
WHERE area_id = ANY(%s);
"""

df = pd.read_sql(query, conn, params=(eu_areas,))
conn.close()

df.to_csv(OUT_PATH, index=False)

print("EU area_ids:", len(eu_areas))
print("EU artists exported:", len(df))
print("Saved:", OUT_PATH)