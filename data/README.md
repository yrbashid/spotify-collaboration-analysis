# Dataset

This project analyzes Spotify artist collaboration networks.

## Recommended Dataset

**Most Streamed Spotify Songs 2023**

1. Visit [Kaggle: Most Streamed Spotify Songs 2023](https://www.kaggle.com/datasets/nelgiriyewithana/top-spotify-songs-2023)
2. Download the dataset
3. Place the CSV file in this `data/` directory

The data loader will automatically detect the format and extract artist collaboration pairs from tracks with multiple credited artists.

## Alternative Datasets

You can also use:
- [Spotify Artist Feature Collaboration Network](https://www.kaggle.com/datasets/jfreyberg/spotify-artist-feature-collaboration-network) — A pre-built edge list of artist collaborations
- Any CSV with an `artist(s)_name` or `artists` column containing comma-separated artist names

## How Collaborations Are Extracted

For track-based datasets, the tool identifies songs with multiple credited artists and creates a network edge between every pair. For example, a track by "Drake, 21 Savage, Travis Scott" produces three edges: Drake-21 Savage, Drake-Travis Scott, and 21 Savage-Travis Scott.
