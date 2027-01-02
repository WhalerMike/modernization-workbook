// Alt text for a stand-in diagram: the description of the approved figure that figures.py puts in its place.
//   const replacementAlt = require("../_build/figure-alt");   replacementAlt("ch07-revocation-path")
const fs = require("fs");
const path = require("path");
const ROOT = path.join(__dirname, "..", "..");
const ENTRIES = Object.values(JSON.parse(fs.readFileSync(path.join(__dirname, "figures.json"), "utf8"))).flat();

module.exports = (name) => {
  const [stem, book] = name.split("/").reverse();
  const entry = ENTRIES.find((e) => e.old === stem)
    || ENTRIES.find((e) => e.figure.endsWith(`/art/${stem}.png`) && (!book || e.figure.includes(`/${book}/`))); // renumbered since
  const DIAGRAMS = path.join(ROOT, "docs", "images", "diagrams");
  const masters = entry
    ? [path.join(ROOT, entry.figure.replace("/art/", "/masters/").replace(".png", ".svg"))]
    : (book ? [book] : fs.readdirSync(DIAGRAMS)).map((b) => path.join(DIAGRAMS, b, "masters", `${stem}.svg`)).filter((f) => fs.existsSync(f));
  if (masters.length !== 1) throw new Error(`no alt text for ${name}: no chapter shows it and figures.json lists no figure for it`);
  const master = fs.readFileSync(masters[0], "utf8");
  const text = { "&lt;": "<", "&gt;": ">", "&quot;": '"', "&#39;": "'", "&apos;": "'", "&amp;": "&" };
  return master.match(/<desc[^>]*>([\s\S]*?)<\/desc>/)[1].trim().replace(/&(?:lt|gt|quot|#39|apos|amp);/g, (m) => text[m]);
};
