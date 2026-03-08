import pandas as pd
import psycopg2

# ---- DATABASE CONNECTION ----
conn = psycopg2.connect(
    host="localhost",
    port=5433,
    database="musicbrainz",
    user="angelinaholopova",
)

# ---- LOAD EU AREA IDS ----
eu_areas = pd.read_csv("data/clean/eu_area_ids.csv")["area_id"].astype(int).tolist()

# ---- BUILD EU COLLABORATION NETWORK ----
query = """
WITH eu_artists AS (
    SELECT artist_id
    FROM mbmini.artist
    WHERE area_id = ANY(%s)
),
eu_artist_recordings AS (
    SELECT acn.artist_id, r.recording_id
    FROM mbmini.recording r
    JOIN mbmini.artist_credit_name acn
        ON acn.artist_credit = r.artist_credit
    JOIN eu_artists ea
        ON ea.artist_id = acn.artist_id
)
SELECT
    ar1.artist_id AS artist_id_1,
    ar2.artist_id AS artist_id_2,
    COUNT(*) AS weight
FROM eu_artist_recordings ar1
JOIN eu_artist_recordings ar2
    ON ar1.recording_id = ar2.recording_id
   AND ar1.artist_id < ar2.artist_id
GROUP BY ar1.artist_id, ar2.artist_id;
"""

print("Building EU collaboration network...")
df = pd.read_sql(query, conn, params=(eu_areas,))

print("Saving network...")
df.to_csv("data/processed/collaborations_eu.csv", index=False)

print("Done.")
conn.close()