"""Run one analysis and draw its chart."""
import io
from matplotlib.figure import Figure
from processing.color_analysis import analyze_color
from processing.texture_analysis import analyze_texture, DIRECTIONS
from processing.edge_analysis import analyze_edges
from processing.fingerprint import make_fingerprint
from processing.comparison import compare

PINK, PLUM, LILAC, MINT = "#FF8FC2", "#4A2C5E", "#D9C8FF", "#BDEBD7"


def fingerprint_of(image):
    return make_fingerprint(analyze_color(image), analyze_texture(image), analyze_edges(image))


def make_result(tool, first, second=None):
    """Return (chart as PNG bytes, explanation) for one button."""
    figure = Figure(figsize=(9, 6), constrained_layout=True)
    if tool == "colors":
        color = analyze_color(first)
        hexes = ["#%02x%02x%02x" % tuple(c) for c in color["colors"]]
        shares = color["proportions"][:len(hexes)]
        panels = figure.subplot_mosaic([["top", "top", "top"], ["Hue", "Saturation", "Brightness"]])
        plot = panels["top"]
        plot.bar(range(len(hexes)), shares, color=hexes, edgecolor=PLUM)
        plot.set_xticks(range(len(hexes)))
        plot.set_xticklabels([f"{h}\n{s:.0%}" for h, s in zip(hexes, shares)])
        plot.set_title("Dominant colors")
        for i, name in enumerate(["Hue", "Saturation", "Brightness"]):
            plot = panels[name]
            plot.bar(range(len(color["histograms"][i])), color["histograms"][i], color=PINK)
            plot.set_title(name)
            plot.set_xlabel("bin (low to high)")
        text = "Taller bars mean that color covers more of the painting."
    elif tool == "texture":
        texture = analyze_texture(first)
        top = max(r.max() for r in texture["responses"]) or 1
        for i, (name, response) in enumerate(zip(DIRECTIONS.values(), texture["responses"])):
            plot = figure.add_subplot(2, 2, i + 1)
            plot.imshow(response, cmap="magma", vmin=0, vmax=top)
            plot.set_title(name)
            plot.axis("off")
        text = texture["text"] + " Bright areas respond strongly. This does not prove physical brushwork."
    elif tool == "edges":
        edge = analyze_edges(first)
        for i, (name, picture) in enumerate([("Canny edges", edge["edges"]), ("Contours", edge["outline"])]):
            plot = figure.add_subplot(1, 2, i + 1)
            plot.imshow(picture, cmap="gray")
            plot.set_title(name)
            plot.axis("off")
        text = f"Edge pixels: {edge['density']:.1%}. Contours found: {edge['count']}."
    elif tool == "fingerprint":
        for i, (name, values) in enumerate(fingerprint_of(first).items()):
            plot = figure.add_subplot(4, 1, i + 1)
            plot.imshow(values[None, :], cmap="RdPu", vmin=0, vmax=1, aspect="auto")
            plot.set_title(f"{name} ({len(values)})")
            plot.set_xticks([])
            plot.set_yticks([])
        text = "48 numbers from 0 to 1. Darker squares are larger values."
    elif tool == "compare":
        if second is None:
            raise ValueError("Please choose a second painting to compare.")
        score, parts = compare(fingerprint_of(first), fingerprint_of(second))
        plot = figure.add_subplot(1, 1, 1)
        plot.barh(list(parts), list(parts.values()), color=[PINK, LILAC, MINT, "#FFE9A8"], edgecolor=PLUM)
        plot.set_xlim(0, 100)
        plot.set_title(f"Visual similarity: {score:.1f} / 100", fontsize=18)
        closest, furthest = max(parts, key=parts.get), min(parts, key=parts.get)
        text = (f"Closest in {closest.lower()}, most different in {furthest.lower()}. "
                "This measures these visual features only, not style or artist.")
    else:
        raise ValueError("Unknown tool.")
    buffer = io.BytesIO()
    figure.savefig(buffer, format="png", dpi=100)
    return buffer.getvalue(), text
