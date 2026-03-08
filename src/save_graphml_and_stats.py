import os
import pandas as pd
import networkx as nx

IN_EDGES = "data/clean/edges_lcc_eu.csv"
OUT_GRAPH = "data/graphs/graph_raw_eu_lcc.graphml"
OUT_STATS = "data/graphs/graph_raw_eu_lcc_stats.txt"

os.makedirs("data/graphs", exist_ok=True)

df = pd.read_csv(IN_EDGES)
df["artist_id_1"] = df["artist_id_1"].astype(int)
df["artist_id_2"] = df["artist_id_2"].astype(int)
df["weight"] = df["weight"].astype(float)

G = nx.Graph()
G.add_weighted_edges_from(
    df[["artist_id_1", "artist_id_2", "weight"]].itertuples(index=False, name=None),
    weight="weight"
)

# basic stats
N = G.number_of_nodes()
E = G.number_of_edges()
density = nx.density(G)

degrees = [d for _, d in G.degree()]
strengths = [sum(float(dd.get("weight", 1.0)) for _, _, dd in G.edges(n, data=True)) for n in G.nodes()]

stats_text = "\n".join([
    "RAW LCC GRAPH STATS",
    f"Nodes (N): {N}",
    f"Edges (E): {E}",
    f"Density: {density}",
    "",
    f"Degree: min={min(degrees)} median={pd.Series(degrees).median()} mean={pd.Series(degrees).mean():.4f} max={max(degrees)}",
    f"Strength: min={min(strengths):.4f} median={pd.Series(strengths).median():.4f} mean={pd.Series(strengths).mean():.4f} max={max(strengths):.4f}",
])

# save
nx.write_graphml(G, OUT_GRAPH)
with open(OUT_STATS, "w", encoding="utf-8") as f:
    f.write(stats_text)

print("Saved graphml:", OUT_GRAPH)
print("Saved stats:", OUT_STATS)
print()
print(stats_text)