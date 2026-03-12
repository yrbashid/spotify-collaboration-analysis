"""
small_world.py
Test whether the collaboration network exhibits small-world properties.
"""

import networkx as nx
import numpy as np


def compute_small_world_metrics(G: nx.Graph) -> dict:
    """
    Compute metrics to test for small-world properties.

    A small-world network has:
    - High clustering coefficient (>> random graph)
    - Short average path length (~= random graph)

    The small-world coefficient sigma = (C/C_rand) / (L/L_rand) > 1
    """
    # Use largest connected component
    if not nx.is_connected(G):
        G = G.subgraph(max(nx.connected_components(G), key=len)).copy()

    n = G.number_of_nodes()
    m = G.number_of_edges()

    # Actual network metrics
    C_actual = nx.average_clustering(G)

    if n < 5000:
        L_actual = nx.average_shortest_path_length(G)
    else:
        L_actual = _sample_avg_path_length(G)

    # Random graph equivalents (Erdos-Renyi)
    p = 2 * m / (n * (n - 1))  # Edge probability
    C_random = p  # Expected clustering for random graph
    L_random = np.log(n) / np.log(n * p) if n * p > 1 else float("inf")

    # Small-world coefficient
    sigma = (C_actual / C_random) / (L_actual / L_random) if C_random > 0 and L_random > 0 else float("inf")

    # Omega: ranges from -1 (lattice) to 0 (small-world) to 1 (random)
    # omega = L_random/L_actual - C_actual/C_lattice
    # Approximate C_lattice as 0.75 (typical for ring lattices)
    C_lattice_approx = 0.75
    omega = (L_random / L_actual) - (C_actual / C_lattice_approx)

    return {
        "clustering_actual": C_actual,
        "clustering_random": C_random,
        "clustering_ratio": C_actual / C_random if C_random > 0 else float("inf"),
        "path_length_actual": L_actual,
        "path_length_random": L_random,
        "path_length_ratio": L_actual / L_random if L_random > 0 else float("inf"),
        "sigma": sigma,
        "omega": omega,
        "is_small_world": sigma > 1,
        "n_nodes": n,
        "n_edges": m,
    }


def _sample_avg_path_length(G: nx.Graph, samples: int = 1000) -> float:
    """Approximate average path length by sampling."""
    import random
    nodes = list(G.nodes())
    total = 0
    count = 0

    for _ in range(samples):
        u, v = random.sample(nodes, 2)
        try:
            total += nx.shortest_path_length(G, u, v)
            count += 1
        except nx.NetworkXNoPath:
            continue

    return total / count if count > 0 else float("inf")


def print_small_world_report(metrics: dict) -> None:
    """Print a formatted small-world analysis report."""
    print("\n" + "=" * 50)
    print("  SMALL-WORLD ANALYSIS")
    print("=" * 50)

    print(f"\nNetwork: {metrics['n_nodes']} nodes, {metrics['n_edges']} edges")

    print(f"\nClustering Coefficient:")
    print(f"  Actual:  {metrics['clustering_actual']:.4f}")
    print(f"  Random:  {metrics['clustering_random']:.6f}")
    print(f"  Ratio:   {metrics['clustering_ratio']:.1f}x")

    print(f"\nAverage Path Length:")
    print(f"  Actual:  {metrics['path_length_actual']:.2f}")
    print(f"  Random:  {metrics['path_length_random']:.2f}")
    print(f"  Ratio:   {metrics['path_length_ratio']:.2f}x")

    print(f"\nSmall-World Coefficient (sigma): {metrics['sigma']:.2f}")
    print(f"Omega: {metrics['omega']:.4f}")

    verdict = "YES" if metrics["is_small_world"] else "NO"
    print(f"\nSmall-World Network? {verdict}")
    print("=" * 50)
