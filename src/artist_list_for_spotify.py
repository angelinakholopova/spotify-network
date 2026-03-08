import os
import pandas as pd

R_PATH = "data/results/artist_r_eu.csv"
ITALY_ARTISTS_PATH = "data/clean/eu_artists.csv"
OUT_PATH = "data/clean/europe_artists_r.csv"

os.makedirs("data/clean", exist_ok=True)

df_r = pd.read_csv(R_PATH)[["artist_id"]].copy()
df_r["artist_id"] = df_r["artist_id"].astype(int)

df_names = pd.read_csv(ITALY_ARTISTS_PATH)[["artist_id", "name"]].copy()
df_names["artist_id"] = df_names["artist_id"].astype(int)
df_names["name"] = df_names["name"].astype(str).str.strip()

df = df_r.merge(df_names, on="artist_id", how="left")

missing = df["name"].isna().sum()
print("Artists with r:", len(df_r))
print("Names matched:", len(df) - missing)
print("Missing names:", missing)

df = df.dropna(subset=["name"]).copy()

df.to_csv(OUT_PATH, index=False)
print("Saved:", OUT_PATH, "rows:", len(df))