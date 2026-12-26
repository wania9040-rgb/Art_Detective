"""Canny edges and contours."""
import cv2
import numpy as np


def analyze_edges(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 1.4)   # reduce noise first
    edges = cv2.Canny(blurred, 50, 150)
    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    contours = [c for c in contours if cv2.arcLength(c, False) >= 20]   # skip tiny specks
    outline = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    cv2.drawContours(outline, contours, -1, (255, 20, 147), 1)
    lengths = [cv2.arcLength(c, False) for c in contours]
    return {"edges": edges, "outline": outline,
            "density": float((edges > 0).mean()),
            "count": len(contours),
            "length": float(np.mean(lengths)) if lengths else 0.0}
