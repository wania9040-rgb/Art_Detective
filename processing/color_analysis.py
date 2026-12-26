"""HSV histograms and K-means dominant colors."""
import cv2
import numpy as np
from sklearn.cluster import KMeans


def analyze_color(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    # Histograms: each one is divided by its total so image size does not matter
    histograms = []
    for channel, bins, top in [(0, 16, 180), (1, 8, 256), (2, 8, 256)]:
        hist = cv2.calcHist([hsv], [channel], None, [bins], [0, top]).flatten()
        histograms.append(hist / hist.sum())

    # Hue is a circle (both ends are red), so turn hue + saturation into x, y
    pixels = hsv.reshape(-1, 3).astype(np.float32)
    angle = pixels[:, 0] * 2 * np.pi / 180
    saturation = pixels[:, 1] / 255
    points = np.column_stack([saturation * np.cos(angle), saturation * np.sin(angle), pixels[:, 2] / 255])

    # Use a random sample of pixels to keep K-means fast
    chosen = np.random.RandomState(42).choice(len(points), min(5000, len(points)), replace=False)
    sample = points[chosen]
    rgb = image.reshape(-1, 3)[chosen][:, ::-1]
    k = min(5, len(np.unique(sample, axis=0)))
    labels = KMeans(n_clusters=k, n_init=4, random_state=42).fit_predict(sample)

    shares = np.bincount(labels, minlength=k) / len(labels)
    order = np.argsort(shares)[::-1]
    colors = [rgb[labels == i].mean(axis=0).astype(int) for i in order]
    proportions = np.zeros(5)
    proportions[:k] = shares[order]
    return {"colors": colors, "proportions": proportions, "histograms": histograms}
