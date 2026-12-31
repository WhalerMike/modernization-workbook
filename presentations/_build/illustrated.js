// Picture tour: walks through a chapter's finished figures, one figure at a time. Each figure is shown whole,
// with its points as real text beside it, and then close up, one region per slide, so its type is readable.
// The close-ups are the same picture with a different crop, joined by PowerPoint's Morph transition, so the
// slide show zooms from one region to the next. `zoom.py` writes the crops and transitions after the build.
//
//   require("../_build/illustrated.js")({ book, title, chapter, dir: __dirname, slides: [...] }, out);
//
// A slide is one of:
//   { cover, sub, line, say }                                      the title slide
//   { part, title, img, alt, points: [...], src, say }             a whole figure with its points
//   { part, title, img, alt, crop: [x0, y0, x1, y1], key | points, src, say }   a close-up; crop in the
//       figure's own coordinates on a 1536-pixel long side; `key` is the line under a wide close-up,
//       `points` sit beside a tall one
//   { part, title, cards: [[head, text], ...], src, say }          a text slide
// `say` is the narration, `src` the Sources line, `ref` (deck-wide) the chapter named in the notes.
const fs = require("fs");
const path = require("path");
const WPM = 150;

module.exports = async function illustrated(deck, out) {
  const D = require("./lib.js")({ book: deck.book, title: deck.title, footer: deck.footer });
  const { HEX, PART, txt, box, tag, bullets, sources } = D;
  let clock = 0;
  const mmss = (s) => `${Math.floor(Math.round(s) / 60)}:${String(Math.round(s) % 60).padStart(2, "0")}`;
  const note = (s, say) => {
    const from = clock;
    clock += (say.trim().split(/\s+/).length * 60) / WPM;
    s.addNotes(`[${mmss(from)}–${mmss(clock)}]  ${say.trim()}\n\nWorkbook: ${deck.ref}`);
  };
  const size = (file) => { const b = fs.readFileSync(file); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
  const zoom = {};
  const seen = new Set();
  deck.slides.forEach((d, i) => {
    if (d.cover) {
      const s = D.titleSlide("Introduction", d.cover, d.sub);
      txt(s, "Series line", [{ text: "Federal Modernization Workbook", options: { bold: true, color: HEX.navy, breakLine: true } },
        { text: d.line, options: { color: HEX.slate } }], { x: 0.8, y: 5.3, w: 8, h: 0.8, fontSize: 16 });
      return note(s, d.say);
    }
    const s = D.content(d.part, d.title);
    tag(s, d.part);
    const color = PART[d.part];
    if (d.img) {
      const file = path.join(deck.dir, "img", `${d.img}.png`);
      const [W, H] = size(file);
      const k = Math.max(W, H) / 1536;
      const c = d.crop || [0, 0, W / k, H / k];
      const cw = c[2] - c[0], ch = c[3] - c[1];
      const side = !!d.points;                                  // text beside the picture, or a key line under it
      const maxW = side ? 7.7 : 12.13, maxH = side ? 5.05 : 4.3, top = 1.45;
      const f = Math.min(maxW / cw, maxH / ch);
      const w = cw * f, h = ch * f;
      const x = side ? 0.6 + (maxW - w) / 2 : (13.33 - w) / 2, y = top + (maxH - h) / 2;
      // The name starts with !! so Morph pairs the pictures of one figure from slide to slide.
      s.addImage({ path: file, objectName: `!!${d.img}`, x, y, w, h, altText: d.alt });
      zoom[i + 1] = { name: `!!${d.img}`, crop: [c[0] * k / W, c[1] * k / H, 1 - c[2] * k / W, 1 - c[3] * k / H], morph: seen.has(d.img) };
      seen.add(d.img);
      if (side) txt(s, "Points", bullets(d.points, 18), { x: 8.6, y: top + 0.1, w: 4.13, h: maxH - 0.2, paraSpaceAfter: 12, valign: "middle", color: HEX.ink });
      else {
        box(s, "Key line card", 0.6, 5.88, 12.13, 0.62, "FFFFFF", color);
        txt(s, "Key line", d.key, { x: 0.8, y: 5.88, w: 11.73, h: 0.62, fontSize: 18, bold: true, color, align: "center", valign: "middle" });
      }
    } else d.cards.forEach((c, j) => {
      const y = 1.5 + j * 0.98;
      box(s, `Card ${j + 1}`, 0.6, y, 12.13, 0.86, j % 2 ? HEX.grey : HEX.navyTint);
      txt(s, `Card ${j + 1} number`, String(j + 1), { x: 0.75, y, w: 0.6, h: 0.86, fontSize: 26, bold: true, color, align: "center", valign: "middle" });
      txt(s, `Card ${j + 1} text`, [{ text: c[0], options: { bold: true, color: HEX.navy, breakLine: true, fontSize: 17 } }, { text: c[1], options: { fontSize: 15 } }],
        { x: 1.5, y, w: 11.0, h: 0.86, valign: "middle" });
    });
    sources(s, `Sources: ${d.src}`);
    note(s, d.say);
  });
  // narrate.py stops at a slide titled exactly "Backup".
  const b = D.content("Backup", "Backup");
  txt(b, "Source list", bullets(deck.backup, 12.5), { x: 0.6, y: 1.5, w: 12.13, h: 5.0, paraSpaceAfter: 5 });
  b.addNotes(`Not narrated.\n\nWorkbook: ${deck.ref}`);
  if (!process.env.APPLY_THEME && !process.env.SKILL) process.env.APPLY_THEME = path.join(__dirname, "theme.js");
  await D.save(out);
  const spec = out.replace(/\.pptx$/, "") + "_zoom.json";
  fs.writeFileSync(spec, JSON.stringify(zoom));
  require("child_process").execFileSync(process.env.PYTHON || "python", [path.join(__dirname, "zoom.py"), out, spec], { stdio: "inherit" });
  fs.unlinkSync(spec);
  console.log(`${deck.slides.length} narrated slides, about ${mmss(clock)} at ${WPM} words a minute`);
};
