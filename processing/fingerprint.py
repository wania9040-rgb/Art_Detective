"""Build the 48-number artistic fingerprint and compare two of them."""
import numpy as np


def make_fingerprint(color, texture, edge):
    per_10k = edge["count"] * 10000 / edge["edges"].size
    # Every group is a set of values from 0 to 1 (fixed scaling)
    return {
        "Color shares": color["proportions"],
        "HSV histograms": np.concatenate(color["histograms"]),
        "Texture": np.clip(np.array(texture["means"] + texture["spreads"]) * 5, 0, 1),
        "Edges": np.clip([edge["density"] / 0.25, per_10k / 30, edge["length"] / 150], 0, 1),
    }
