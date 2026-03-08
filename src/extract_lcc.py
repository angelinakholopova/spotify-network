import os
import pandas as pd
import networkx as nx

IN_EDGES = "data/clean/edges_eu.csv" 
OUT_EDGES_LCC = "data/clean/edges_lcc_eu.csv"
OUT_NODES_LCC = "data/clean/nodes_lcc_eu.csv"

os.makedirs("data/clean", exist_ok=True)

# 1) load cleaned edges
df = pd.read_csv(IN_EDGES)
df["artist_id_1"] = df["artist_id_1"].astype(int)
df["artist_id_2"] = df["artist_id_2"].astype(int)
df["weight"] = df["weight"].astype(float)

# 2) build graph
G = nx.Graph()
G.add_weighted_edges_from(
    df[["artist_id_1", "artist_id_2", "weight"]].itertuples(index=False, name=None),
    weight="weight"
)

print("Full graph:", "nodes", G.number_of_nodes(), "edges", G.number_of_edges())

# 3) largest connected component
lcc_nodes = max(nx.connected_components(G), key=len)
H = G.subgraph(lcc_nodes).copy()

print("LCC graph:", "nodes", H.number_of_nodes(), "edges", H.number_of_edges())

# 4) filter edges to LCC and save
df_lcc = df[
    df["artist_id_1"].isin(lcc_nodes) & df["artist_id_2"].isin(lcc_nodes)
].copy()
df_lcc.to_csv(OUT_EDGES_LCC, index=False)

# 5) save nodes list
pd.DataFrame({"artist_id": sorted(lcc_nodes)}).to_csv(OUT_NODES_LCC, index=False)

print("Saved:", OUT_EDGES_LCC, "rows:", len(df_lcc))
print("Saved:", OUT_NODES_LCC, "nodes:", len(lcc_nodes))