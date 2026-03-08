import os
import math
import pandas as pd
import networkx as nx

# Baseline backbone 
IN_GRAPH = "data/graphs/graph_backbone_eu_a03.graphml"

# Итоговый файл по плану
OUT_R = "data/results/artist_r_eu.csv"
OUT_TOP = "data/results/artist_r_top50_eu.csv"
OUT_STATS = "data/results/artist_r_sanity_eu.txt"

os.makedirs("data/results", exist_ok=True)

def to_int_nodes(G: nx.Graph) -> nx.Graph:
    mapping = {}
    for n in list(G.nodes()):
        try:
            mapping[n] = int(n)
        except Exception:
            pass
    return nx.relabel_nodes(G, mapping) if mapping else G

# ---- Load graph ----
G = nx.read_graphml(IN_GRAPH)
G = to_int_nodes(G)

N = G.number_of_nodes()
E = G.number_of_edges()
print("Backbone:", IN_GRAPH)
print("Nodes:", N, "Edges:", E)

# ---- PageRank (weighted) ----
pr = nx.pagerank(G, weight="weight")  # dict node -> score

# ---- Degree & Strength ----
deg = dict(G.degree())
strength = {}
for n in G.nodes():
    strength[n] = sum(float(d.get("weight", 1.0)) for _, _, d in G.edges(n, data=True))

df = pd.DataFrame({
    "artist_id": list(pr.keys()),
    "pagerank": list(pr.values()),
    "degree": [deg[n] for n in pr.keys()],
    "strength": [strength[n] for n in pr.keys()],
})

# ---- r versions ----
df["r"] = df["pagerank"]

# log-scale
df["log_r"] = df["r"].apply(lambda x: math.log(x + 1e-18))

# нормализация в [0,1] 
rmin, rmax = df["r"].min(), df["r"].max()
df["r_minmax"] = (df["r"] - rmin) / (rmax - rmin) if rmax > rmin else 0.0

# ---- Sanity checks ----
corr_pr_degree = df["pagerank"].corr(df["degree"])
corr_pr_strength = df["pagerank"].corr(df["strength"])

df = df.sort_values("pagerank", ascending=False)

# save outputs
df.to_csv(OUT_R, index=False)
df.head(50).to_csv(OUT_TOP, index=False)

sanity_lines = [
    "R (PageRank) SANITY CHECKS",
    f"Graph: {IN_GRAPH}",
    f"Nodes: {N}",
    f"Edges: {E}",
    "",
    f"corr(PageRank, degree):   {corr_pr_degree:.6f}",
    f"corr(PageRank, strength): {corr_pr_strength:.6f}",
    "",
    "Top-10 by PageRank (artist_id, pagerank, degree, strength):",
]
top10 = df.head(10)[["artist_id", "pagerank", "degree", "strength"]]
for row in top10.itertuples(index=False):
    sanity_lines.append(f"{row.artist_id}\t{row.pagerank:.8e}\tdeg={row.degree}\tstrength={row.strength:.1f}")

with open(OUT_STATS, "w", encoding="utf-8") as f:
    f.write("\n".join(sanity_lines) + "\n")

print("Saved:", OUT_R)
print("Saved:", OUT_TOP)
print("Saved:", OUT_STATS)
print("\n".join(sanity_lines[:8]))
print("\nTop 10:")
print(top10.to_string(index=False))