"""
community.py
Community detection and analysis using the Louvain algorithm.
"""

import pandas as pd
import networkx as nx
from collections import Counter


def detect_communities(G: nx.Graph, resolution: float = 1.0) -> dict:
    """
    Detect communities using the Louvain method.

    Args:
        G: NetworkX graph
        resolution: Higher values produce more communities

    Returns:
        Dict with 'partition' (node -> community_id), 'modularity',
        'num_communities', and 'community_sizes'.
    """
    try:
        import community as community_louvain
        partition = community_louvain.best_partition(G, resolution=resolution)
        modularity = community_louvain.modularity(partition, G)
    except ImportError:
        # Fallback to NetworkX greedy modularity
        print("python-louvain not installed. Using NetworkX greedy modularity.")
        communities_generator = nx.community.greedy_modularity_communities(G)
        partition = {}
        for i, comm in enumerate(communities_generator):
            for node in comm:
                partition[node] = i
        modularity = nx.community.modularity(G, [{n for n, c in partition.items() if c == cid} for cid in set(partition.values())])

    community_sizes = Counter(partition.values())
    num_communities = len(community_sizes)

    print(f"Detected {num_communities} communities (modularity: {modularity:.4f})")

    return {
        "partition": partition,
        "modularity": modularity,
        "num_communities": num_communities,
        "community_sizes": dict(community_sizes.most_common()),
    }


def get_community_members(partition: dict, community_id: int) -> list[str]:
    """Get all artists in a specific community."""
    return [node for node, cid in partition.items() if cid == community_id]


def get_community_summary(G: nx.Graph, partition: dict) -> pd.DataFrame:
    """
    Summarize each community's key statistics.
    """
    community_ids = set(partition.values())
    summaries = []

    for cid in sorted(community_ids):
        members = [n for n, c in partition.items() if c == cid]
        subgraph = G.subgraph(members)

        summaries.append({
            "community_id": cid,
            "size": len(members),
            "internal_edges": subgraph.number_of_edges(),
            "density": nx.density(subgraph) if len(members) > 1 else 0,
            "avg_clustering": nx.average_clustering(subgraph) if len(members) > 1 else 0,
        })

    return pd.DataFrame(summaries).sort_values("size", ascending=False).reset_index(drop=True)
