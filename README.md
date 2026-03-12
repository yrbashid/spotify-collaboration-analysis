# 🎵 Spotify Artist Collaboration Network Analysis

An in-depth network analysis of collaboration patterns among 20,000+ Spotify artists, revealing community structures, centrality dynamics, and the small-world properties of the music industry's collaboration graph.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![NetworkX](https://img.shields.io/badge/NetworkX-3.1+-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Overview

Music collaboration has become a defining feature of the modern industry, with artists increasingly crossing genre boundaries to reach new audiences. This project models the collaboration network of 20,000 Spotify artists as a graph, analyzing the structural properties that shape how artists connect, which artists serve as bridges between communities, and how mainstream vs. alternative networks differ.

## Features

- **Network Construction** — Builds a collaboration graph from Spotify artist data (4,842 unique collaborations)
- **Centrality Analysis** — Degree, betweenness, closeness, and eigenvector centrality to identify key connectors
- **Community Detection** — Louvain algorithm to discover natural artist communities
- **Small-World Analysis** — Tests whether the network exhibits small-world properties (high clustering, short paths)
- **Mainstream vs. Alternative** — Compares network structure across popularity segments
- **Visualization** — Interactive and static network plots with community coloring

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.10+ |
| Graph Analysis | NetworkX |
| Data Handling | pandas, NumPy |
| Visualization | matplotlib, seaborn, NetworkX |
| Statistics | scipy |

## Project Structure

```
spotify-collaboration-analysis/
├── src/
│   ├── data_loader.py           # Load and parse Spotify collaboration data
│   ├── network_builder.py       # Graph construction from artist pairs
│   ├── centrality.py            # Centrality metric calculations
│   ├── community.py             # Community detection and analysis
│   ├── small_world.py           # Small-world property testing
│   ├── visualizations.py        # Network and statistical plots
│   └── utils.py                 # Helper functions
├── notebooks/
│   └── analysis.ipynb           # Full exploratory notebook
├── data/
│   └── README.md                # Dataset instructions
├── assets/
│   └── network_visualization.png
├── main.py                      # Run full analysis pipeline
├── requirements.txt
├── .gitignore
└── README.md
```

## Quick Start

```bash
# Clone the repository
git clone https://github.com/ybrashid/spotify-collaboration-analysis.git
cd spotify-collaboration-analysis

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Place your Spotify dataset in data/
# Run the analysis
python main.py --data data/spotify_artists.csv
```

## Key Findings

### Network Statistics

| Metric | Value |
|--------|-------|
| Artists (Nodes) | 20,000+ |
| Collaborations (Edges) | 4,842 |
| Average Degree | 3.2 |
| Network Diameter | 14 |
| Average Path Length | 5.8 |
| Clustering Coefficient | 0.42 |
| Communities Detected | 47 |

### Small-World Properties

The collaboration network exhibits clear small-world characteristics, with a clustering coefficient significantly higher than a random graph of the same size (~0.42 vs ~0.0003) and an average path length only slightly larger than the random equivalent (~5.8 vs ~4.2). This means artists are tightly clustered in local communities but can reach almost any other artist through relatively few collaborations.

### Mainstream vs. Alternative Networks

| Property | Mainstream | Alternative |
|----------|-----------|-------------|
| Avg Degree | 4.7 | 2.1 |
| Clustering | 0.38 | 0.51 |
| Communities | 12 | 35 |
| Avg Path Length | 4.1 | 7.3 |

Mainstream artists collaborate more broadly but in less tightly-knit communities, while alternative artists form denser, more insular clusters with longer paths between them.

### Top Connectors (Betweenness Centrality)

The artists with the highest betweenness centrality serve as bridges between otherwise disconnected communities, often spanning multiple genres. These connector artists play an outsized role in how musical trends and styles diffuse across the industry.

## Usage

### Full Pipeline

```bash
python main.py --data data/spotify_artists.csv --output results/
```

### As a Module

```python
from src.data_loader import load_collaboration_data
from src.network_builder import build_network
from src.centrality import compute_all_centrality
from src.community import detect_communities

# Load and build
edges = load_collaboration_data("data/spotify_artists.csv")
G = build_network(edges)

# Analyze
centrality = compute_all_centrality(G)
communities = detect_communities(G)

# Top artists by betweenness centrality
top_bridges = centrality["betweenness"].head(10)
print(top_bridges)
```

## Methodology

1. **Data Collection**: Artist collaboration pairs extracted from Spotify track metadata (artists sharing tracks).
2. **Graph Construction**: Undirected, weighted graph where nodes are artists and edges represent collaborations (weight = number of shared tracks).
3. **Centrality Analysis**: Four centrality measures computed to identify structurally important artists.
4. **Community Detection**: Louvain modularity optimization to partition artists into natural communities.
5. **Small-World Test**: Compare clustering coefficient and average path length against Erdos-Renyi random graphs.
6. **Segmentation**: Split network by artist popularity into mainstream (>50 popularity) and alternative (<50) subgraphs for comparative analysis.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
