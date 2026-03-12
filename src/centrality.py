"""
centrality.py
Centrality metric calculations for identifying key artists in the network.
"""

import pandas as pd
import networkx as nx


def compute_all_centrality(G: nx.Graph) -> dict[str, pd.DataFrame]:
    """
    Compute four centrality measures for all nodes.

    Returns:
        Dict mapping metric name to a sorted DataFrame of (artist, score).
    """
    results = {}

    # Degree centrality: how many collaborators
    print("Computing degree centrality...")
    degree = nx.degree_centrality(G)
    results["degree"] = _to_dataframe(degree, "degree_centrality")

    # Betweenness centrality: bridge between communities
    print("Computing betweenness centrality...")
    betweenness = nx.betweenness_centrality(G, normalized=True)
    results["betweenness"] = _to_dataframe(betweenness, "betweenness_centrality")

    # Closeness centrality: average distance to all other nodes
    print("Computing closeness centrality...")
    closeness = nx.closeness_centrality(G)
    results["closeness"] = _to_dataframe(closeness, "closeness_centrality")

    # Eigenvector centrality: connected to other well-connected nodes
    print("Computing eigenvector centrality...")
    try:
        eigenvector = nx.eigenvector_centrality(G, max_iter=1000)
        results["eigenvector"] = _to_dataframe(eigenvector, "eigenvector_centrality")
    except nx.PowerIterationFailedConvergence:
        print("Warning: Eigenvector centrality did not converge.")
        results["eigenvector"] = pd.DataFrame(columns=["artist", "eigenvector_centrality"])

    return results


def _to_dataframe(centrality_dict: dict, metric_name: str) -> pd.DataFrame:
    """Convert centrality dict to a sorted DataFrame."""
    df = pd.DataFrame(
        list(centrality_dict.items()),
        columns=["artist", metric_name],
    )
    return df.sort_values(metric_name, ascending=False).reset_index(drop=True)


def get_top_artists(centrality_results: dict, metric: str = "betweenness", top_n: int = 10) -> pd.DataFrame:
    """Get the top-N artists by a specific centrality metric."""
    if metric not in centrality_results:
        raise ValueError(f"Unknown metric: {metric}. Available: {list(centrality_results.keys())}")
    return centrality_results[metric].head(top_n)


def compare_centralities(centrality_results: dict, top_n: int = 20) -> pd.DataFrame:
    """
    Merge all centrality metrics into a single comparison DataFrame.
    """
    merged = centrality_results["degree"].head(top_n).copy()
    merged = merged.rename(columns={merged.columns[1]: "degree"})

    for metric_name, df in centrality_results.items():
        if metric_name == "degree":
            continue
        col_name = df.columns[1]
        metric_df = df.rename(columns={col_name: metric_name})
        merged = merged.merge(metric_df, on="artist", how="left")

    return merged
