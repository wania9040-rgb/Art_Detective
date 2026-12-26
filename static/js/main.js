const chosen = {};   // slot name -> painting path on the server
const get = id => document.getElementById(id);
let latest = 0;      // used to ignore answers that arrive too late

function clearResult(message) {
  latest++;
  get("chart").hidden = true;
  get("score").textContent = get("numbers").textContent = "";
  get("text").textContent = message;
}

const address = ref => "/image?p=" + encodeURIComponent(ref);

// Build each picker: framed preview, upload button and dataset gallery
fetch("/api/paintings").then(r => r.json()).then(paintings => {
  document.querySelectorAll(".picker").forEach(box => {
    box.innerHTML = `<h3>${box.dataset.title}</h3><div class="frame"><img hidden alt="Selected painting"></div>
      <input type="file" accept=".jpg,.jpeg,.png,.bmp" aria-label="Upload a painting">
      <br><select aria-label="Dataset style"></select><div class="thumbs"></div>`;
    const preview = box.querySelector(".frame img");
    const styles = box.querySelector("select");
    const thumbs = box.querySelector(".thumbs");
    const use = ref => {
      chosen[box.dataset.slot] = ref;
      preview.src = address(ref);
      preview.hidden = false;
      clearResult("Painting selected. Now press a button.");
    };
    box.querySelector("input").onchange = async event => {
      if (!event.target.files[0]) return;
      const form = new FormData();
      form.append("file", event.target.files[0]);
      try {
        const answer = await (await fetch("/api/upload", {method: "POST", body: form})).json();
        if (answer.ref) use(answer.ref); else clearResult(answer.error);
      } catch (error) {
        clearResult("Upload failed. The file must be an image under 20 MB.");
      }
    };
    new Set(paintings.map(p => p.split("/")[1])).forEach(s => styles.add(new Option(s)));
    styles.onchange = () => {
      thumbs.textContent = paintings.length ? "" : "No dataset paintings yet. Run select_images.py.";
      paintings.filter(p => p.split("/")[1] === styles.value).forEach(ref => {
        const picture = document.createElement("img");
        picture.src = address(ref);
        picture.loading = "lazy";
        picture.alt = picture.title = ref.split("/")[2];
        picture.tabIndex = 0;
        picture.onclick = () => use(ref);
        picture.onkeydown = e => { if (e.key === "Enter") use(ref); };
        thumbs.appendChild(picture);
      });
    };
    styles.onchange();
  });
});

document.querySelectorAll("button[data-tool]").forEach(button => button.onclick = async () => {
  document.querySelectorAll("button").forEach(b => b.classList.toggle("on", b === button));
  clearResult("Investigating... 🔎");
  const number = latest;
  try {
    const response = await fetch("/api/analyze", {method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({tool: button.dataset.tool, ...chosen})});
    const answer = await response.json();
    if (number !== latest) return;
    get("text").textContent = answer.error || answer.text;
    if (!answer.picture) return;
    get("chart").src = "data:image/png;base64," + answer.picture;
    get("chart").hidden = false;
    if (answer.score !== undefined)
      get("score").textContent = `${answer.score}% similar · Euclidean distance ${answer.distance} (0 = identical features)`;
    for (const [name, values] of Object.entries(answer.numbers || {})) {
      const line = document.createElement("p");
      line.className = "numbers";
      line.textContent = `${name}: [${values.join(", ")}]`;
      get("numbers").appendChild(line);
    }
  } catch (error) {
    clearResult("Could not get a result. Check the terminal running app.py.");
  }
});
