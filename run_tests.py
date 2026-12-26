"""Test every dataset painting and save one sample result of each kind per style."""
import os
from app import paintings
from processing.charts import make_result
from processing.preprocessing import load_image

files, failed, sampled, previous = paintings(), 0, set(), None
os.makedirs("outputs", exist_ok=True)
for path in files:
    style = path.split("/")[1]
    try:
        image = load_image(path)
        for tool in ["colors", "texture", "edges", "fingerprint", "compare"]:
            if tool == "compare" and previous is None:
                continue
            picture, _ = make_result(tool, image, previous)
            if style not in sampled:
                with open(f"outputs/{style}_{tool}.png", "wb") as file:
                    file.write(picture)
        sampled.add(style)
        previous = image
    except Exception as error:
        failed += 1
        print("FAILED", path, error)
print("Tested:", len(files), "Failed:", failed)
