"""Art Detective Flask website. Run: python app.py  then open http://127.0.0.1:5000/"""
import base64, glob, os, uuid
from flask import Flask, abort, jsonify, render_template, request, send_file
from processing.preprocessing import load_image
from processing.charts import make_result, fingerprint_of
from processing.comparison import compare

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024   # 20 MB upload limit
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs("uploads", exist_ok=True)
STYLES = ["Impressionism", "Cubism", "Expressionism", "Realism"]


def paintings():
    """Paintings in the four style folders (dataset/removed is never shown)."""
    return [p.replace("\\", "/") for s in STYLES for p in sorted(glob.glob(f"dataset/{s}/*.jpg"))]


def checked(ref):
    """Only allow files from the dataset list or the uploads folder."""
    uploads = [p.replace("\\", "/") for p in glob.glob("uploads/*")]
    if ref not in paintings() + uploads:
        raise ValueError("Please choose a painting first.")
    return ref


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analysis")
def analysis():
    return render_template("analysis.html")


@app.route("/comparison")
def comparison():
    return render_template("comparison.html")


@app.route("/api/paintings")
def painting_list():
    return jsonify(paintings())


@app.route("/image")
def image():
    try:
        return send_file(os.path.abspath(checked(request.args.get("p"))))
    except ValueError:
        abort(404)


@app.post("/api/upload")
def upload():
    file = request.files.get("file")
    extension = os.path.splitext(file.filename)[1].lower() if file else ""
    if extension not in [".jpg", ".jpeg", ".png", ".bmp"]:
        return jsonify(error="Please upload a JPG, PNG or BMP image."), 400
    ref = f"uploads/{uuid.uuid4().hex}{extension}"
    file.save(ref)
    try:
        load_image(ref)
    except ValueError as error:
        os.remove(ref)
        return jsonify(error=str(error)), 400
    return jsonify(ref=ref)


@app.post("/api/analyze")
def analyze():
    data = request.get_json()
    tool = data.get("tool")
    try:
        first = load_image(checked(data.get("first")))
        second = load_image(checked(data.get("second"))) if tool == "compare" else None
        picture, text = make_result(tool, first, second)
    except ValueError as error:
        return jsonify(error=str(error)), 400
    answer = {"picture": base64.b64encode(picture).decode(), "text": text}
    if tool == "fingerprint":
        answer["numbers"] = {name: [round(float(v), 3) for v in values]
                             for name, values in fingerprint_of(first).items()}
    if tool == "compare":
        score, _ = compare(fingerprint_of(first), fingerprint_of(second))
        answer["score"] = round(score, 1)
        answer["distance"] = round(1 - score / 100, 3)
    return jsonify(answer)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
