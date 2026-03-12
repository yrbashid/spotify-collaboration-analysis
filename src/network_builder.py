"""
network_builder.py
Construct and summarize collaboration graphs using NetworkX.
"""

import pandas as pd
import networkx as nx


def build_network(edges: pd.DataFrame) -> nx.Graph:
    """
    Build an undirected weighted graph from collaboration edges.

    Args:
        edges: DataFrame with columns artist_1, artist_2, weight

    Returns:
        NetworkX Graph
    """
    G = nx.Graph()

    for _, row in edges.iterrows():
        G.add_edge(
            row["artist_1"],
            row["artist_2"],
            weight=row.get("weight", 1),
        )

    print(f"Network built: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    return G


def get_network_summary(G: nx.Graph) -> dict:
    """Compute basic network statistics."""
    # Use largest connected component for path-based metrics
    if nx.is_connected(G):
        largest_cc = G
    else:
        largest_cc = G.subgraph(max(nx.connected_components(G), key=len)).copy()

    summary = {
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "density": nx.density(G),
        "avg_degree": sum(dict(G.degree()).values()) / G.number_of_nodes(),
        "connected_components": nx.number_connected_components(G),
        "largest_component_size": largest_cc.number_of_nodes(),
        "avg_clustering": nx.average_clustering(G),
    }

    # Path-based metrics on largest component (can be slow for large graphs)
    if largest_cc.number_of_nodes() < 5000:
        summary["avg_path_length"] = nx.average_shortest_path_length(largest_cc)
        summary["diameter"] = nx.diameter(largest_cc)
    else:
        # Approximate for large graphs
        summary["avg_path_length"] = _approximate_avg_path_length(largest_cc)
        summary["diameter"] = "N/A (graph too large for exact computation)"

    return summary


def _approximate_avg_path_length(G: nx.Graph, samples: int = 500) -> float:
    """Approximate average path length by sampling random node pairs."""
    import random
    nodes = list(G.nodes())
    total = 0
    count = 0

    for _ in range(samples):
        u, v = random.sample(nodes, 2)
        try:
            length = nx.shortest_path_length(G, u, v)
            total += length
            count += 1
        except nx.NetworkXNoPath:
            continue

    return total / count if count > 0 else float("inf")


def filter_by_popularity(G: nx.Graph, artist_metadata: pd.DataFrame, threshold: int = 50) -> tuple[nx.Graph, nx.Graph]:
    """
    Split network into mainstream and alternative subgraphs.

    Args:
        G: Full collaboration graph
        artist_metadata: DataFrame with 'artist' and 'popularity' columns
        threshold: Popularity score cutoff (default 50)

    Returns:
        Tuple of (mainstream_graph, alternative_graph)
    """
    pop_dict = dict(zip(artist_metadata["artist"], artist_metadata.get("popularity", [50] * len(artist_metadata))))

    mainstream_nodes = [n for n in G.nodes() if pop_dict.get(n, 0) >= threshold]
    alternative_nodes = [n for n in G.nodes() if pop_dict.get(n, 0) < threshold]

    mainstream_G = G.subgraph(mainstream_nodes).copy()
    alternative_G = G.subgraph(alternative_nodes).copy()

    return mainstream_G, alternative_G
