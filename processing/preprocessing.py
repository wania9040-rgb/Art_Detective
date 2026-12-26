"""Load a painting safely and resize it."""
import cv2
import numpy as np


def load_image(path, max_side=512):
    try:
        # fromfile + imdecode also works with non-English file names on Windows
        data = np.fromfile(path, dtype=np.uint8)
        image = cv2.imdecode(data, cv2.IMREAD_COLOR)
    except (OSError, cv2.error):
        image = None
    if image is None:
        raise ValueError("This file is missing or is not a valid image.")
    # Shrink large images, keeping the aspect ratio
    scale = max_side / max(image.shape[:2])
    if scale < 1:
        image = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return image
