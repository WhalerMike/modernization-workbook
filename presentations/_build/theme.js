// Write the workbook's theme colors into a built deck: pptxgenjs sets the theme's fonts but keeps Office's palette.
// lib.js save() calls applyTheme(); point $APPLY_THEME at this file where the pptx skill isn't installed
// (a GitHub runner, for example). illustrated.js uses it when neither $APPLY_THEME nor $SKILL is set.
const fs = require("fs");
const JSZip = require(require.resolve("jszip", { paths: [require.resolve("pptxgenjs")] }));
const SLOTS = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"];

exports.applyTheme = async (deck, theme) => {
  const zip = await JSZip.loadAsync(fs.readFileSync(deck));
  const colors = SLOTS.map((s) => {
    if (!/^[0-9A-F]{6}$/i.test(theme.colors[s] || "")) throw new Error(`theme color ${s} is not six hex digits`);
    return `<a:${s}><a:srgbClr val="${theme.colors[s]}"/></a:${s}>`;
  }).join("");
  const name = theme.name.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
  for (const part of Object.keys(zip.files).filter((f) => /^ppt\/theme\/theme\d+\.xml$/.test(f))) {
    const xml = await zip.file(part).async("string");
    const done = xml.replace(/<a:clrScheme\b[\s\S]*?<\/a:clrScheme>/, () => `<a:clrScheme name="${name}">${colors}</a:clrScheme>`)
      .replace(/(<a:theme\b[^>]*\bname=")[^"]*"/, (_, a) => `${a}${name}"`);
    if (!done.includes(colors)) throw new Error(`${part}: no color scheme found`);
    zip.file(part, done);
  }
  fs.writeFileSync(deck, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
};
