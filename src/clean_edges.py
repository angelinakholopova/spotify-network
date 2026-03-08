import os
import pandas as pd

IN_PATH = "data/processed/collaborations_eu.csv"
OUT_EDGES = "data/clean/edges_eu.csv"
OUT_NODES = "data/clean/nodes_eu.csv"

os.makedirs("data/clean", exist_ok=True)

df = pd.read_csv(IN_PATH)

# 1) safety: self-loops (обычно их нет)
df = df[df["artist_id_1"] != df["artist_id_2"]].copy()

# 2) undirected canonical ordering
u = df[["artist_id_1", "artist_id_2"]].min(axis=1)
v = df[["artist_id_1", "artist_id_2"]].max(axis=1)
df["artist_id_1"] = u.astype(int)
df["artist_id_2"] = v.astype(int)

# 3) aggregate duplicates (sum weights)
df = df.groupby(["artist_id_1", "artist_id_2"], as_index=False)["weight"].sum()

# save edges
df.to_csv(OUT_EDGES, index=False)

# 4) nodes list
nodes = pd.Index(df["artist_id_1"]).append(pd.Index(df["artist_id_2"])).unique()
pd.DataFrame({"artist_id": nodes.astype(int)}).to_csv(OUT_NODES, index=False)

print("Saved:", OUT_EDGES, "rows:", len(df))
print("Saved:", OUT_NODES, "nodes:", len(nodes))