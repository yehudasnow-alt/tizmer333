/* חיתוך דפי אייקונים (מ־tamara-icons.mjs) לאייקונים בודדים לאתר
 * הרצה: node scripts/slice-icons.mjs <תיקייה עם sheet-XX.jpg/png + sheet-XX.json>
 * כל משבצת → צורה לבנה על שקוף, חתוכה, ממורכזת ובגודל אחיד, ב־assets/icons/solid/<key>.webp
 * ובסוף מתעדכן assets/js/icon-set.js. צריך sharp:  npm i --no-save sharp */
import fs from "node:fs";
import path from "node:path";
const sharp = (await import("sharp")).default;

const IN = process.argv[2];
if (!IN) { console.error("node scripts/slice-icons.mjs <folder>"); process.exit(1); }
const OUT = path.resolve("assets/icons/solid");
fs.mkdirSync(OUT, { recursive: true });

/* שחור על לבן → לבן על שקוף, חתוך, 168px בתוך 192px */
async function toMask(buf, w, h) {
  const out = Buffer.alloc(w * h * 4);
  for (let i = 0; i < w * h; i++) {
    const a = Math.max(0, Math.min(255, Math.round((255 - buf[i] - 28) * 1.22)));
    out[i * 4] = out[i * 4 + 1] = out[i * 4 + 2] = 255; out[i * 4 + 3] = a;
  }
  const t = await sharp(out, { raw: { width: w, height: h, channels: 4 } }).trim({ threshold: 10 }).toBuffer({ resolveWithObject: true });
  return sharp(t.data, { raw: { width: t.info.width, height: t.info.height, channels: 4 } })
    .resize(168, 168, { fit: "contain", background: { r: 255, g: 255, b: 255, alpha: 0 } })
    .extend({ top: 12, bottom: 12, left: 12, right: 12, background: { r: 255, g: 255, b: 255, alpha: 0 } })
    .webp({ lossless: true }).toBuffer();
}

let n = 0;
for (const jf of fs.readdirSync(IN).filter((f) => /^sheet-\d+\.json$/.test(f)).sort()) {
  const meta = JSON.parse(fs.readFileSync(path.join(IN, jf), "utf8"));
  const img = fs.readdirSync(IN).find((f) => f.startsWith(meta.sheet + ".") && !f.endsWith(".json"));
  if (!img) { console.log("✗ חסרה תמונה ל־" + meta.sheet); continue; }
  const { data, info } = await sharp(path.join(IN, img)).flatten({ background: "#fff" }).greyscale().raw().toBuffer({ resolveWithObject: true });
  const cw = info.width / meta.cols, ch = info.height / meta.rows;
  for (const [i, key] of meta.icons.entries()) {
    const c = i % meta.cols, r = Math.floor(i / meta.cols);
    /* משבצת עם שוליים פנימיים קטנים, כדי לא לתפוס קצה של אייקון שכן */
    const pad = Math.round(cw * 0.03);
    const x0 = Math.round(c * cw) + pad, y0 = Math.round(r * ch) + pad, w = Math.round(cw) - 2 * pad, h = Math.round(ch) - 2 * pad;
    const cell = Buffer.alloc(w * h);
    for (let y = 0; y < h; y++) data.copy(cell, y * w, (y0 + y) * info.width + x0, (y0 + y) * info.width + x0 + w);
    fs.writeFileSync(path.join(OUT, key + ".webp"), await toMask(cell, w, h));
    n++;
  }
  console.log("✓", meta.sheet, meta.icons.length);
}
const have = fs.readdirSync(OUT).filter((f) => f.endsWith(".webp")).map((f) => f.slice(0, -5)).sort();
fs.writeFileSync(path.resolve("assets/js/icon-set.js"), `/* נוצר אוטומטית ע"י scripts/gen-icons.mjs / slice-icons.mjs */\n(window.Tamara = window.Tamara || {}).SOLID_ICONS = ${JSON.stringify(Object.fromEntries(have.map((k) => [k, 1])))};\n`);
console.log(`נחתכו ${n} · בסט ${have.length}`);
