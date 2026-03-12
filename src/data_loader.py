"""
data_loader.py
Load and parse Spotify artist collaboration data.

Supports two formats:
1. Edge list: CSV with 'artist_1' and 'artist_2' columns
2. Track list: CSV with an artist column containing comma-separated artist names
   (e.g., the Kaggle "Most Streamed Spotify Songs 2023" dataset)
"""

import pandas as pd
from pathlib import Path
from itertools import combinations


def load_collaboration_data(filepath: str) -> pd.DataFrame:
    """
    Load a Spotify dataset and detect its format automatically.

    Supports:
        - Edge list CSVs (columns: artist_1, artist_2)
        - Track list CSVs (column: artist(s)_name or artists)

    Returns DataFrame of collaboration edges with artist_1, artist_2 columns.
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {filepath}")

    # Try different encodings (Spotify 2023 dataset uses latin1)
    for encoding in ["utf-8", "latin1", "cp1252"]:
        try:
            df = pd.read_csv(filepath, encoding=encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError(f"Could not read {filepath} with any supported encoding")

    # Standardize column names
    df.columns = df.columns.str.lower().str.strip().str.replace(" ", "_")

    # Detect format and extract edges
    if "artist_1" in df.columns and "artist_2" in df.columns:
        print(f"Detected edge list format ({len(df)} rows)")
        return df

    # Look for artist name column (handles multiple naming conventions)
    artist_col = None
    for col_name in ["artist(s)_name", "artists", "artist_name", "artist"]:
        if col_name in df.columns:
            artist_col = col_name
            break

    if artist_col is None:
        raise ValueError(
            f"Could not find artist column. Available columns: {list(df.columns)}"
        )

    print(f"Detected track list format using column '{artist_col}'")
    edges = _extract_collaborations_from_tracks(df, artist_col)
    return edges


def _extract_collaborations_from_tracks(df: pd.DataFrame, artist_col: str) -> pd.DataFrame:
    """
    Extract collaboration pairs from a track-based dataset.

    For each track with multiple artists, creates an edge between
    every pair of collaborating artists.
    """
    all_edges = []

    # Check for popularity/streams column
    popularity_col = None
    for col in ["streams", "popularity", "stream"]:
        if col in df.columns:
            popularity_col = col
            break

    for _, row in df.iterrows():
        raw = str(row[artist_col])
        # Split on comma (standard separator in Spotify datasets)
        artists = [a.strip() for a in raw.split(",") if a.strip()]

        if len(artists) < 2:
            continue

        # Get popularity if available
        pop = 0
        if popularity_col:
            try:
                pop = int(str(row[popularity_col]).replace(",", ""))
            except (ValueError, TypeError):
                pop = 0

        # Create edges for every pair of artists on the track
        for a1, a2 in combinations(artists, 2):
            all_edges.append({
                "artist_1": a1,
                "artist_2": a2,
                "popularity": pop,
            })

    edges_df = pd.DataFrame(all_edges)
    print(f"Extracted {len(edges_df)} collaboration pairs from {len(df)} tracks")
    return edges_df


def extract_edges(df: pd.DataFrame, artist_col_1: str = "artist_1", artist_col_2: str = "artist_2") -> pd.DataFrame:
    """
    Extract unique collaboration edges with weights.

    Weight = number of tracks two artists share.
    """
    edges = df[[artist_col_1, artist_col_2]].copy()
    edges.columns = ["artist_1", "artist_2"]

    # Sort each pair alphabetically to avoid duplicates (A-B same as B-A)
    edges["pair"] = edges.apply(
        lambda row: tuple(sorted([row["artist_1"], row["artist_2"]])), axis=1
    )

    # Count collaborations per pair
    edge_weights = edges.groupby("pair").size().reset_index(name="weight")
    edge_weights["artist_1"] = edge_weights["pair"].apply(lambda x: x[0])
    edge_weights["artist_2"] = edge_weights["pair"].apply(lambda x: x[1])
    edge_weights = edge_weights.drop(columns=["pair"])

    # Remove self-loops
    edge_weights = edge_weights[edge_weights["artist_1"] != edge_weights["artist_2"]]

    print(f"Extracted {len(edge_weights)} unique collaboration edges")
    return edge_weights


def get_artist_metadata(df: pd.DataFrame) -> pd.DataFrame:
    """Extract unique artist metadata (popularity, etc.)."""
    artists_1 = df[["artist_1"]].rename(columns={"artist_1": "artist"})
    artists_2 = df[["artist_2"]].rename(columns={"artist_2": "artist"})

    if "popularity" in df.columns:
        artists_1 = artists_1.copy()
        artists_2 = artists_2.copy()
        artists_1["popularity"] = df["popularity"].values
        artists_2["popularity"] = df["popularity"].values

    artists = pd.concat([artists_1, artists_2])

    # Keep the highest popularity per artist
    if "popularity" in artists.columns:
        artists = artists.groupby("artist", as_index=False)["popularity"].max()
    else:
        artists = artists.drop_duplicates(subset=["artist"])

    print(f"Found {len(artists)} unique artists")
    return artists
