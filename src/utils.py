"""
utils.py
Helper functions and configuration.
"""

import os

RESULTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "results")
ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")


def ensure_dirs():
    """Create output directories."""
    for d in [RESULTS_DIR, ASSETS_DIR]:
        os.makedirs(d, exist_ok=True)
