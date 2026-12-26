"""Gabor filters show which stripe or stroke directions stand out."""
import cv2
import numpy as np

# Filter angle -> direction of the strokes it responds to
DIRECTIONS = {0: "vertical", 45: "diagonal /", 90: "horizontal", 135: "diagonal \\"}


def analyze_texture(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    responses, means, spreads = [], [], []
    for angle in DIRECTIONS:
        kernel = cv2.getGaborKernel((21, 21), 4, np.radians(angle), 10, 0.5, 0)
        kernel -= kernel.mean()            # flat areas now give zero
        kernel /= np.abs(kernel).sum()     # keep responses between 0 and 1
        response = np.abs(cv2.filter2D(gray, cv2.CV_32F, kernel))
        responses.append(response)
        means.append(float(response.mean()))
        spreads.append(float(response.std()))

    strongest = list(DIRECTIONS.values())[int(np.argmax(means))]
    average = np.mean(means)
    amount = "smooth" if average < 0.02 else "moderately textured" if average < 0.06 else "strongly textured"
    if max(means) < 1.2 * average:
        direction = "No single direction clearly stands out."
    else:
        direction = f"The {strongest} patterns are the strongest."
    return {"responses": responses, "means": means, "spreads": spreads,
            "text": f"This painting looks {amount}. {direction}"}
