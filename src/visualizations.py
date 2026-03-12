"""
visualizations.py
Network and statistical visualization functions.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import networkx as nx


def plot_network(G: nx.Graph, partition: dict | None = None, figsize: tuple = (16, 12),
                 node_size_metric: str = "degree", save_path: str | None = None):
    """
    Visualize the collaboration network with optional community coloring.

    Args:
        G: NetworkX graph
        partition: Community partition dict (node -> community_id)
        figsize: Figure size
        node_size_metric: 'degree' or 'betweenness' for node sizing
        save_path: Optional path to save the figure
    """
    fig, ax = plt.subplots(figsize=figsize)

    # Layout
    pos = nx.spring_layout(G, k=0.5, iterations=50, seed=42)

    # Node sizes based on degree
    degrees = dict(G.degree())
    max_degree = max(degrees.values()) if degrees else 1
    node_sizes = [30 + (degrees[n] / max_degree) * 500 for n in G.nodes()]

    # Node colors based on community
    if partition:
        num_communities = len(set(partition.values()))
        cmap = cm.get_cmap("tab20", num_communities)
        node_colors = [cmap(partition.get(n, 0)) for n in G.nodes()]
    else:
        node_colors = "#2196F3"

    # Draw
    nx.draw_networkx_edges(G, pos, alpha=0.1, width=0.5, ax=ax)
    nx.draw_networkx_nodes(G, pos, node_size=node_sizes, node_color=node_colors, alpha=0.7, ax=ax)

    ax.set_title("Spotify Artist Collaboration Network", fontsize=18, fontweight="bold")
    ax.axis("off")

    plt.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.show()


def plot_degree_distribution(G: nx.Graph, save_path: str | None = None):
    """Plot degree distribution on log-log scale."""
    degrees = [d for _, d in G.degree()]
    degree_counts = pd.Series(degrees).value_counts().sort_index()

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Histogram
    axes[0].hist(degrees, bins=50, color="#FF9800", edgecolor="white", alpha=0.8)
    axes[0].set_xlabel("Degree (Number of Collaborators)")
    axes[0].set_ylabel("Count")
    axes[0].set_title("Degree Distribution")
    axes[0].axvline(np.mean(degrees), color="red", linestyle="--", label=f"Mean: {np.mean(degrees):.1f}")
    axes[0].legend()

    # Log-log plot
    axes[1].scatter(degree_counts.index, degree_counts.values, s=20, color="#9C27B0", alpha=0.7)
    axes[1].set_xscale("log")
    axes[1].set_yscale("log")
    axes[1].set_xlabel("Degree (log)")
    axes[1].set_ylabel("Frequency (log)")
    axes[1].set_title("Degree Distribution (Log-Log)")

    plt.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.show()


def plot_centrality_comparison(centrality_results: dict, top_n: int = 15, save_path: str | None = None):
    """Bar charts comparing top artists across centrality metrics."""
    metrics = ["degree", "betweenness", "closeness"]
    available = [m for m in metrics if m in centrality_results]

    fig, axes = plt.subplots(1, len(available), figsize=(6 * len(available), 8))
    if len(available) == 1:
        axes = [axes]

    colors = ["#2196F3", "#4CAF50", "#FF9800"]

    for ax, metric, color in zip(axes, available, colors):
        df = centrality_results[metric].head(top_n)
        col = df.columns[1]
        ax.barh(df["artist"], df[col], color=color, alpha=0.8)
        ax.set_xlabel(metric.replace("_", " ").title())
        ax.set_title(f"Top {top_n} by {metric.title()} Centrality")
        ax.invert_yaxis()

    plt.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.show()


def plot_community_sizes(community_data: dict, save_path: str | None = None):
    """Bar chart of community sizes."""
    sizes = community_data["community_sizes"]
    sorted_sizes = sorted(sizes.items(), key=lambda x: x[1], reverse=True)
    labels = [f"C{cid}" for cid, _ in sorted_sizes[:20]]
    values = [s for _, s in sorted_sizes[:20]]

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar(labels, values, color="#4CAF50", edgecolor="white", alpha=0.8)
    ax.set_xlabel("Community")
    ax.set_ylabel("Number of Artists")
    ax.set_title(f"Community Sizes (Top 20 of {community_data['num_communities']})")
    plt.xticks(rotation=45)
    plt.tight_layout()

    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.show()
