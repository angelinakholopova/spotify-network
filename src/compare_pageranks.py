import os
import pandas as pd
import networkx as nx

GRAPHS = {
    "raw": "data/graphs/graph_raw_it_lcc.graphml",
    "a05": "data/graphs/graph_backbone_it_a05.graphml",
    "a03": "data/graphs/graph_backbone_it_a03.graphml",
    "a01": "data/graphs/graph_backbone_it_a01.graphml",
}

os.makedirs("data/results", exist_ok=True)


def to_int_nodes(G: nx.Graph) -> nx.Graph:
    mapping = {}
    for n in list(G.nodes()):
        try:
            mapping[n] = int(n)
        except Exception:
            pass
    return nx.relabel_nodes(G, mapping) if mapping else G


def compute_pagerank(path):
    G = nx.read_graphml(path)
    G = to_int_nodes(G)
    pr = nx.pagerank(G, weight="weight")
    return pd.DataFrame({
        "artist_id": list(pr.keys()),
        path: list(pr.values())
    })


# ---- Compute PR for all graphs ----
dfs = []
for name, path in GRAPHS.items():
    print(f"Computing PR for {name}...")
    df = compute_pagerank(path)
    df = df.rename(columns={path: f"pr_{name}"})
    dfs.append(df)

# ---- Merge on artist_id (outer join, fill missing with 0) ----
from functools import reduce

df_all = reduce(lambda left, right: pd.merge(left, right, on="artist_id", how="outer"), dfs)
df_all = df_all.fillna(0)

# ---- Correlation matrix ----
corr = df_all.drop(columns=["artist_id"]).corr()

print("\n=== PageRank Correlation Matrix ===")
print(corr)

# ---- Top-50 overlap ----
def top_overlap(col1, col2, k=50):
    top1 = set(df_all.sort_values(col1, ascending=False)["artist_id"].head(k))
    top2 = set(df_all.sort_values(col2, ascending=False)["artist_id"].head(k))
    return len(top1 & top2)

print("\n=== Top-50 Overlap ===")
pairs = [("pr_raw", "pr_a05"), ("pr_raw", "pr_a03"), ("pr_raw", "pr_a01")]
for c1, c2 in pairs:
    overlap = top_overlap(c1, c2)
    print(f"{c1} vs {c2}: {overlap}/50 overlap")

# Save merged results
df_all.to_csv("data/results/pagerank_comparison.csv", index=False)
print("\nSaved merged PageRank table to data/results/pagerank_comparison.csv")