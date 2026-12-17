import "./style.css";
import palettes from "./preview.json";
import { $, writer, inspect, query, notice, short } from "./wallet";
let key = "",
  css = "";
Object.keys(palettes[0]).forEach((name, i) =>
  $(i < 7 ? "ink" : "paper").add(new Option(name, name)),
);
function show(samples, min) {
  $("proof").replaceChildren();
  for (const s of samples) {
    const panel = document.createElement("article");
    panel.style.color = s.ink;
    panel.style.background = s.paper;
    if (s.ratio < min) {
      panel.style.color =
        parseInt(s.paper.slice(1, 3), 16) > 180 ? "#131313" : "#fff";
      panel.className = "low";
    }
    panel.innerHTML = "<small></small><b>Aa</b><div></div><strong></strong>";
    panel.children[1].style.color = s.ink;
    panel.children[0].textContent =
      s.mode.toUpperCase() + " / " + (s.ratio >= min ? "PASS" : "LOW");
    panel.children[2].textContent = s.ink + " × " + s.paper;
    panel.children[3].textContent = (s.ratio / 10000).toFixed(4) + " : 1";
    $("proof").append(panel);
  }
}
function preview() {
  key = "";
  history.replaceState(null, "", location.pathname);
  $("actions").hidden = true;
  $("edition").textContent = "LOCAL PREVIEW";
  $("reason").textContent =
    "Sample only · check both modes to create a signed receipt.";
  const lum = (h) =>
    h
      .slice(1)
      .match(/../g)
      .map((x) => parseInt(x, 16) / 255)
      .reduce(
        (sum, c, i) =>
          sum +
          [0.2126, 0.7152, 0.0722][i] *
            (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4),
        0.05,
      );
  show(
    palettes.map((p, i) => {
      const ink = p[$("ink").value],
        paper = p[$("paper").value],
        q = lum(ink) / lum(paper);
      return {
        ink,
        paper,
        mode: i ? "dark" : "light",
        ratio: Math.floor(10000 * Math.max(q, 1 / q)),
      };
    }),
    Number($("min").value),
  );
}
for (const id of ["ink", "paper", "min"]) $(id).onchange = preview;
async function open(id) {
  const r = await inspect(id);
  $("actions").hidden = true;
  key = id;
  history.replaceState(null, "", "?receipt=" + key);
  $("ink").value = r.ink;
  $("paper").value = r.paper;
  $("min").value = r.minimum;
  show(r.samples, r.minimum);
  $("edition").textContent = "#" + id + " / " + r.status;
  $("reason").textContent =
    short(r.issuer) +
    " · " +
    (r.status === "ISSUED"
      ? "Both modes passed. Drift checks: " + (r.checks || 0)
      : r.status === "HELD"
        ? "Below threshold in " +
          r.samples
            .filter((s) => s.ratio < r.minimum)
            .map((s) => s.mode)
            .join(" & ") +
          ". Choose a different pair."
        : "Tokens changed. Issue a new receipt.");
  if (r.status === "ISSUED") {
    css = await query("css", id);
    $("actions").hidden = false;
  }
}
const send = writer(({ result }) => open(JSON.parse(result)));
$("issue").onclick = () =>
  send("issue", [$("ink").value, $("paper").value, Number($("min").value)]);
$("check").onclick = () => send("recheck", [key]);
$("download").onclick = async () => {
  const id = key;
  try {
    const value = await query("css", id);
    if (id !== key || css !== value) throw Error();
    const a = document.createElement("a");
    a.download = "chromapact-" + id + ".css";
    a.href = URL.createObjectURL(new Blob([value], { type: "text/css" }));
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  } catch {
    notice("Export unavailable. Reload the receipt.");
  }
};
$("recent").onclick = async () => {
  try {
    const id = await query("latest");
    if (id === "0") return notice("No receipts yet");
    await open(id);
  } catch (e) {
    notice(e.message);
  }
};
const id = new URLSearchParams(location.search).get("receipt");
if (id && /^\d+$/.test(id))
  open(id).catch(() => notice("Could not load receipt. Retry."));
else preview();
