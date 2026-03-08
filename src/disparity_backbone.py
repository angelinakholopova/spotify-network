import os
import math
import networkx as nx

IN_GRAPH = "data/graphs/graph_raw_eu_lcc.graphml"
OUT_DIR = "data/graphs"

ALPHAS = [0.5, 0.3, 0.1]


def to_int_nodes(G: nx.Graph) -> nx.Graph:
    """GraphML часто читает node ids как строки — приведём к int где можно."""
    mapping = {}
    for n in list(G.nodes()):
        try:
            mapping[n] = int(n)
        except Exception:
            pass
    return nx.relabel_nodes(G, mapping) if mapping else G


def disparity_pvalue(p_ij: float, k_i: int) -> float:
    """
    Disparity filter p-value:
    alpha_ij = 1 - (1 - p_ij)^(k_i - 1)
    Smaller alpha_ij => edge is more significant for node i.
    """
    if k_i <= 1:
        return 1.0
    p_ij = max(0.0, min(1.0, float(p_ij)))
    return 1.0 - (1.0 - p_ij) ** (k_i - 1)


def multiscale_backbone(G: nx.Graph, alpha_thr: float) -> nx.Graph:
    # strength s_i and degree k_i
    strength = {}
    degree = {}
    for n in G.nodes():
        degree[n] = G.degree(n)
        s = 0.0
        for _, _, d in G.edges(n, data=True):
            s += float(d.get("weight", 1.0))
        strength[n] = s

    H = nx.Graph()
    H.add_nodes_from(G.nodes(data=True))

    kept_edges = 0
    for u, v, d in G.edges(data=True):
        w = float(d.get("weight", 1.0))
        if strength[u] <= 0 or strength[v] <= 0:
            continue

        p_u = w / strength[u]
        p_v = w / strength[v]
        a_u = disparity_pvalue(p_u, degree[u])
        a_v = disparity_pvalue(p_v, degree[v])

        # OR rule: keep if significant for at least one endpoint
        if (a_u < alpha_thr) or (a_v < alpha_thr):
            H.add_edge(u, v, weight=w, alpha_u=a_u, alpha_v=a_v)
            kept_edges += 1

    # remove isolates created by filtering
    isolates = [n for n in H.nodes() if H.degree(n) == 0]
    H.remove_nodes_from(isolates)

    return H


def write_stats(path: str, lines: list[str]):
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    G = nx.read_graphml(IN_GRAPH)
    G = to_int_nodes(G)

    n0, e0 = G.number_of_nodes(), G.number_of_edges()
    print("Input graph:", IN_GRAPH)
    print(f"Nodes={n0}, Edges={e0}")

    for a in ALPHAS:
        H = multiscale_backbone(G, alpha_thr=a)
        n1, e1 = H.number_of_nodes(), H.number_of_edges()

        tag = str(a).replace(".", "")  # 0.05 -> "005"
        out_graph = os.path.join(OUT_DIR, f"graph_backbone_eu_a{tag}.graphml")
        out_stats = os.path.join(OUT_DIR, f"graph_backbone_eu_a{tag}_stats.txt")

        nx.write_graphml(H, out_graph)

        lines = [
            "DISPARITY BACKBONE STATS",
            f"alpha_threshold: {a}",
            "",
            f"INPUT:  nodes={n0} edges={e0}",
            f"OUTPUT: nodes={n1} edges={e1}",
            "",
            f"edge_retention: {e1/e0:.4f}",
            f"node_retention: {n1/n0:.4f}",
        ]
        write_stats(out_stats, lines)

        print(f"alpha={a} -> nodes={n1} edges={e1} | saved {out_graph}")
        print(f"  stats: {out_stats}")

    print("Done.")


if __name__ == "__main__":
    main()