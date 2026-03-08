import os
import time
import pandas as pd
from dotenv import load_dotenv

import spotipy
from spotipy.oauth2 import SpotifyClientCredentials


IN_ARTISTS = "data/clean/europe_artists_r.csv"
OUT_SPOTIFY = "data/raw_tables/spotify_artists_eu.csv"
OUT_S = "data/results/artist_s_eu.csv"

# Как много артистов обрабатывать за один запуск (маленькими шагами)
BATCH_N = 600

# Пауза между запросами, чтобы не упираться в лимиты
SLEEP_S = 0.15

# Сколько результатов брать у Spotify search
SEARCH_LIMIT = 5


def ensure_dirs():
    os.makedirs("data/raw_tables", exist_ok=True)
    os.makedirs("data/results", exist_ok=True)


def init_spotify():
    load_dotenv()
    return spotipy.Spotify(auth_manager=SpotifyClientCredentials())


def pick_best(items):
    """Пока берём top-1 результат Spotify (самый релевантный по их ранжированию)."""
    if not items:
        return None
    return items[0]


def main():
    ensure_dirs()
    sp = init_spotify()

    df_names = pd.read_csv(IN_ARTISTS)
    if not {"artist_id", "name"}.issubset(df_names.columns):
        raise ValueError(f"Expected columns artist_id,name in {IN_ARTISTS}, got {df_names.columns.tolist()}")

    df_names["artist_id"] = df_names["artist_id"].astype(int)
    df_names["name"] = df_names["name"].astype(str).str.strip()

    # load cache if exists
    if os.path.exists(OUT_SPOTIFY):
        df_sp = pd.read_csv(OUT_SPOTIFY)
        if len(df_sp):
            df_sp["artist_id"] = df_sp["artist_id"].astype(int)
        done = set(df_sp["artist_id"].tolist()) if len(df_sp) else set()
        print("Loaded cache:", OUT_SPOTIFY, "rows:", len(df_sp))
    else:
        df_sp = pd.DataFrame(columns=[
            "artist_id", "mb_name",
            "spotify_id", "spotify_name",
            "popularity", "followers",
            "match_rank", "query"
        ])
        done = set()
        print("No cache found, will create:", OUT_SPOTIFY)

    todo = df_names[~df_names["artist_id"].isin(done)].copy()
    print("Total artists:", len(df_names))
    print("Remaining to fetch:", len(todo))

    if len(todo) == 0:
        print("Nothing to do.")
    else:
        todo = todo.head(BATCH_N)
        new_rows = []

        for _, row in todo.iterrows():
            mb_id = int(row["artist_id"])
            name = row["name"]

            q = f'artist:"{name}"'
            try:
                res = sp.search(q=q, type="artist", limit=SEARCH_LIMIT)
                items = res.get("artists", {}).get("items", [])
                best = pick_best(items)

                if best is None:
                    new_rows.append({
                        "artist_id": mb_id,
                        "mb_name": name,
                        "spotify_id": None,
                        "spotify_name": None,
                        "popularity": None,
                        "followers": None,
                        "match_rank": None,
                        "query": q
                    })
                else:
                    new_rows.append({
                        "artist_id": mb_id,
                        "mb_name": name,
                        "spotify_id": best.get("id"),
                        "spotify_name": best.get("name"),
                        "popularity": best.get("popularity"),
                        "followers": (best.get("followers") or {}).get("total"),
                        "match_rank": 1,
                        "query": q
                    })

            except Exception as e:
                # сохраняем как "неудача", чтобы не ломать батч
                new_rows.append({
                    "artist_id": mb_id,
                    "mb_name": name,
                    "spotify_id": None,
                    "spotify_name": None,
                    "popularity": None,
                    "followers": None,
                    "match_rank": None,
                    "query": q
                })
                print("Error for", mb_id, name, "->", repr(e))

            time.sleep(SLEEP_S)

        df_new = pd.DataFrame(new_rows)
        df_sp = pd.concat([df_sp, df_new], ignore_index=True)
        df_sp.to_csv(OUT_SPOTIFY, index=False)
        print("Appended:", len(df_new), "Saved:", OUT_SPOTIFY, "total rows:", len(df_sp))

    # Build S table (can be partial while cache is incomplete)
    df_sp2 = df_sp.copy()
    df_sp2["popularity"] = pd.to_numeric(df_sp2["popularity"], errors="coerce")
    df_sp2["S"] = df_sp2["popularity"] / 100.0

    df_sp2[["artist_id", "S", "popularity", "spotify_id", "spotify_name", "followers", "mb_name"]].to_csv(
        OUT_S, index=False
    )
    coverage = df_sp2["popularity"].notna().mean() if len(df_sp2) else 0.0
    print("Saved:", OUT_S)
    print(f"Popularity coverage in cache: {coverage:.3f}")


if __name__ == "__main__":
    main()