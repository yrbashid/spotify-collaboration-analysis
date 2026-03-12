"""
main.py
Run the full Spotify artist collaboration network analysis pipeline.
"""

import argparse
import os

from src.data_loader import load_collaboration_data, extract_edges, get_artist_metadata
from src.network_builder import build_network, get_network_summary, filter_by_popularity
from src.centrality import compute_all_centrality, get_top_artists, compare_centralities
from src.community import detect_communities, get_community_summary
from src.small_world import compute_small_world_metrics, print_small_world_report
from src.visualizations import (
    plot_network,
    plot_degree_distribution,
    plot_centrality_comparison,
    plot_community_sizes,
)
from src.utils import ensure_dirs


def main():
    parser = argparse.ArgumentParser(description="Spotify Collaboration Network Analysis")
    parser.add_argument("--data", "-d", required=True, help="Path to collaboration CSV")
    parser.add_argument("--output", "-o", default="results/", help="Output directory")
    parser.add_argument("--no-plots", action="store_true", help="Skip plot generation")
    args = parser.parse_args()

    ensure_dirs()
    os.makedirs(args.output, exist_ok=True)

    # Step 1: Load data
    print("\n=== LOADING DATA ===")
    df = load_collaboration_data(args.data)
    edges = extract_edges(df)
    metadata = get_artist_metadata(df)

    # Step 2: Build network
    print("\n=== BUILDING NETWORK ===")
    G = build_network(edges)
    summary = get_network_summary(G)
    print("\nNetwork Summary:")
    for key, value in summary.items():
        print(f"  {key}: {value}")

    # Step 3: Centrality analysis
    print("\n=== CENTRALITY ANALYSIS ===")
    centrality = compute_all_centrality(G)
    print("\nTop 10 Artists by Betweenness Centrality:")
    print(get_top_artists(centrality, "betweenness", 10).to_string(index=False))

    # Step 4: Community detection
    print("\n=== COMMUNITY DETECTION ===")
    communities = detect_communities(G)
    comm_summary = get_community_summary(G, communities["partition"])
    print("\nTop 10 Communities:")
    print(comm_summary.head(10).to_string(index=False))

    # Step 5: Small-world analysis
    print("\n=== SMALL-WORLD ANALYSIS ===")
    sw_metrics = compute_small_world_metrics(G)
    print_small_world_report(sw_metrics)

    # Step 6: Mainstream vs Alternative
    print("\n=== MAINSTREAM VS ALTERNATIVE ===")
    if "popularity" in metadata.columns:
        mainstream_G, alt_G = filter_by_popularity(G, metadata)
        print(f"Mainstream: {mainstream_G.number_of_nodes()} artists, {mainstream_G.number_of_edges()} edges")
        print(f"Alternative: {alt_G.number_of_nodes()} artists, {alt_G.number_of_edges()} edges")

    # Step 7: Visualizations
    if not args.no_plots:
        print("\n=== GENERATING VISUALIZATIONS ===")
        plot_degree_distribution(G, save_path=os.path.join(args.output, "degree_distribution.png"))
        plot_centrality_comparison(centrality, save_path=os.path.join(args.output, "centrality_comparison.png"))
        plot_community_sizes(communities, save_path=os.path.join(args.output, "community_sizes.png"))

        # Network visualization (subsample if large)
        if G.number_of_nodes() < 2000:
            plot_network(G, communities["partition"], save_path=os.path.join(args.output, "network.png"))
        else:
            print("Network too large for full visualization. Plotting largest community...")
            from src.community import get_community_members
            largest_cid = max(communities["community_sizes"], key=communities["community_sizes"].get)
            members = get_community_members(communities["partition"], largest_cid)
            sub_G = G.subgraph(members)
            plot_network(sub_G, save_path=os.path.join(args.output, "largest_community.png"))

    print("\nAnalysis complete!")


if __name__ == "__main__":
    main()
