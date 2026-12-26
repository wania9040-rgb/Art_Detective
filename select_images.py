"""Pick 40 paintings per style, skipping subjects that may be inappropriate."""
import glob, os, re
import cv2
import kagglehub
import pandas as pd
from processing.preprocessing import load_image

os.chdir(os.path.dirname(os.path.abspath(__file__)))
# Title words that suggest nudity or gore. This is a text filter, so it can miss some.
BLOCKED = (r"(^|[-_])(nudes?|naked|bathers?|bathing|bath|venus|odalisque|erotic\w*|nymphs?|leda|susanna|olympia|"
           r"toilette|torso|model|lovers?|kiss|brothel|prostitutes?|courtesan|sleeping|reclining|adam|eve|"
           r"dead|death|corpse|slaughter\w*|execution|massacre|murder|suicide|skulls?|wounded)([-_.]|\d|$)")
BLOCKED_ARTISTS = ["egon schiele"]
# Paintings you moved into dataset/removed are never picked again
removed = {os.path.basename(p) for p in glob.glob("dataset/removed/*")}
os.makedirs("dataset/removed", exist_ok=True)

table = pd.read_csv("dataset/classes.csv").drop_duplicates("phash")
chosen = []
for style in ["Impressionism", "Cubism", "Expressionism", "Realism"]:
    rows = table[table.filename.str.startswith(style + "/") & (table.genre == f"['{style}']")]
    rows = rows.sample(frac=1, random_state=42).groupby("artist").head(3)
    os.makedirs(f"dataset/{style}", exist_ok=True)
    saved = 0
    for _, row in rows.iterrows():
        if saved == 40:
            break
        title = os.path.basename(row.filename)
        target = f"dataset/{row.filename}"
        blocked = (re.search(BLOCKED, title, re.I) or row.artist.strip() in BLOCKED_ARTISTS
                   or title in removed)
        if blocked:
            if os.path.exists(target):
                os.remove(target)
            continue
        try:
            if not os.path.exists(target):
                source = kagglehub.dataset_download("steubk/wikiart", path=row.filename)
                cv2.imencode(".jpg", load_image(source, max_side=800))[1].tofile(target)
            chosen.append(row)
            saved += 1
            print(style, saved, title)
        except Exception as error:
            print("Skipped", row.filename, error)
    print(style, "saved:", saved)

pd.DataFrame(chosen).to_csv("dataset/selected_paintings.csv", index=False)
