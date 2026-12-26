"""Euclidean distance between two normalized fingerprints."""
import numpy as np

# (weight, largest possible distance). Color, texture and edges get 1/3 each.
GROUPS = {"Color shares": (1 / 6, np.sqrt(2)), "HSV histograms": (1 / 6, np.sqrt(6)),
          "Texture": (1 / 3, np.sqrt(8)), "Edges": (1 / 3, np.sqrt(3))}


def compare(first, second):
    parts, total = {}, 0
    for name, (weight, largest) in GROUPS.items():
        distance = np.linalg.norm(first[name] - second[name]) / largest   # Euclidean, 0 to 1
        parts[name] = 100 * (1 - distance)
        total += weight * distance ** 2
    return float(100 * (1 - np.sqrt(total))), parts
