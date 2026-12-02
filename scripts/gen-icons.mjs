/* אייקונים מלאים (Solid) לכל האתר, בעזרת מודל התמונות של גוגל (Gemini / Nano Banana)
 *
 * הרצה:   GEMINI_API_KEY=המפתח_שלכם node scripts/gen-icons.mjs
 * אפשרויות (משתני סביבה):
 *   ICON_MODEL   מודל התמונות (ברירת מחדל gemini-3.1-flash-image)
 *   ONLY         רק חלק מהאייקונים, למשל ONLY=am-jacuzzi,am-sauna  או  ONLY=am-   (כל מה שמתחיל ב־)
 *   FORCE=1      ליצור מחדש גם אייקונים שכבר קיימים
 *
 * כל אייקון נשמר כצורה לבנה על רקע שקוף ב־assets/icons/solid/<key>.webp.
 * האתר צובע אותו ב־CSS (mask), ולכן את הצבע בוחרים בפאנל הניהול ולא צריך ליצור מחדש.
 * המפתח לא נשמר בשום קובץ: הוא נקרא רק ממשתנה הסביבה. */
import fs from "node:fs";
import path from "node:path";

const KEY = process.env.GEMINI_API_KEY || process.env.GOOGLE_API_KEY;
if (!KEY) { console.error("חסר מפתח: הריצו עם GEMINI_API_KEY=... node scripts/gen-icons.mjs"); process.exit(1); }
let sharp;
try { sharp = (await import("sharp")).default; } catch { console.error("חסרה הספרייה sharp: הריצו קודם  npm i --no-save sharp"); process.exit(1); }

const MODELS = [process.env.ICON_MODEL, "gemini-3.1-flash-image", "gemini-2.5-flash-image"].filter(Boolean);
const OUT = path.resolve("assets/icons/solid");
fs.mkdirSync(OUT, { recursive: true });

/* מה מצויר בכל אייקון (באנגלית, כי המודל מדייק יותר) */
const SUBJECTS = {
  "am-ac": "air conditioner unit with airflow lines", "am-accessible": "wheelchair accessibility symbol", "am-balcony": "balcony with railing",
  "am-bbq": "barbecue grill", "am-beach_near": "beach umbrella with waves", "am-breakfast": "coffee cup with croissant", "am-chef": "chef hat",
  "am-design": "designer armchair with a sparkle", "am-espresso": "espresso machine", "am-events": "party balloons", "am-fenced_pool": "swimming pool with a safety fence",
  "am-fireplace": "fireplace with flame", "am-garden": "tree on a lawn", "am-heated_pool": "swimming pool with heat waves", "am-indoor_pool": "pool under a roof",
  "am-jacuzzi": "hot tub with bubbles", "am-jacuzzi_room": "bathtub with bubbles", "am-karaoke": "microphone", "am-kids": "playground slide",
  "am-kids_pool": "small kids pool with a rubber duck", "am-kids_room": "child bed with a teddy bear", "am-kitchen": "cooking pot on a stove",
  "am-kosher": "kosher certificate badge", "am-mamad": "shield with a house (safe room)", "am-mamad_host": "shield with a house and a person",
  "am-outdoor_shower": "outdoor shower head with water drops", "am-parking": "parking P sign", "am-pets": "dog paw print", "am-pingpong": "ping pong paddle and ball",
  "am-plata": "Shabbat hot plate with a covered pot", "am-private_pool": "swimming pool with ladder", "am-romantic": "two hearts", "am-sauna": "sauna bucket with steam",
  "am-secluded": "single cabin among trees", "am-shabbat": "two Shabbat candles", "am-shared_pool": "swimming pool with two people icons", "am-shelter": "bunker shelter door",
  "am-smart_tv": "flat television", "am-snooker": "billiard ball and cue", "am-spa": "lotus flower", "am-stone": "stone brick wall",
  "am-synagogue_near": "synagogue building with Star of David", "am-trails_near": "hiking boot", "am-urn": "hot water urn with tap", "am-view": "mountains with sun",
  "am-wifi": "wifi signal", "am-winery_near": "wine glass and grapes",
  "aud-bachelor": "party popper", "aud-couples": "two people with a heart", "aud-families": "parents with a child", "aud-friends": "three friends",
  "aud-groups": "group of people", "aud-honeymoon": "two rings with a heart", "aud-religious": "kiddush cup",
  "ben-evacuees": "house with a heart", "ben-reservists": "military beret", "ben-seniors": "older person with a cane", "ben-soldiers": "military helmet", "ben-students": "graduation cap",
  "deals": "price tag with percent", "direct": "chat bubble", "explore": "compass", "fact-baths": "shower", "fact-bedrooms": "double bed", "fact-beds": "single bed",
  "fact-checkin": "key", "fact-checkout": "door with arrow out", "fact-guests": "two people", "fact-minnights": "moon with calendar", "fact-units": "row of small houses",
  "favorites": "heart", "join": "house with plus sign", "lastminute": "stopwatch with lightning", "magazine": "open magazine", "newsletter": "envelope",
  "nosmoke": "no smoking sign", "party": "music note", "quiet": "moon and stars", "recent": "clock with back arrow", "support": "headset",
  "tonight": "crescent moon", "weekend": "calendar", "verified": "badge with check mark",
  "place-attraction": "ferris wheel", "place-history": "ancient columns", "place-nature": "mountain with tree", "place-restaurant": "fork and knife",
  "place-spa": "massage stones with leaf", "place-view": "binoculars", "place-water": "water drop", "place-winery": "wine bottle and glass",
  "rev-breakfast": "plate with egg", "rev-clean": "sparkling spray bottle", "rev-facilities": "toolbox", "rev-host": "hand holding a heart",
  "rev-maintain": "wrench", "rev-privacy": "closed eye", "rev-treats": "gift box", "rev-value": "coins",
  "type-all": "grid of four squares", "type-apartment": "apartment building", "type-boutique": "boutique hotel facade with awning", "type-cabin": "wooden log cabin",
  "type-cave": "cave entrance", "type-compound": "several houses together", "type-loft": "loft window with stairs", "type-suite": "bed with a star",
  "type-villa": "villa with a pool", "type-zimmer": "small cottage with chimney"
};

const STYLE = "A single flat solid glyph icon of {S}. Style: modern filled UI icon set, bold rounded geometric shapes, soft rounded corners, " +
  "consistent thick weight, small cut-out details and occasional tiny accent dots or sparkles, no outlines, no gradients, no shading, no text. " +
  "Pure black (#000000) shape centered on a pure white (#FFFFFF) background, generous padding around it, perfectly square composition.";

const only = (process.env.ONLY || "").split(",").map((x) => x.trim()).filter(Boolean);
const keys = Object.keys(SUBJECTS).filter((k) => !only.length || only.some((o) => (o.endsWith("-") ? k.startsWith(o) : k === o)));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function generate(prompt) {
  let last = "";
  for (const model of MODELS) {
    for (let attempt = 0; attempt < 3; attempt++) {
      const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "x-goog-api-key": KEY },
        body: JSON.stringify({ contents: [{ parts: [{ text: prompt }] }], generationConfig: { responseModalities: ["IMAGE"], imageConfig: { aspectRatio: "1:1" } } })
      });
      if (r.status === 404) { last = model + ": לא נמצא"; break; }
      if (r.status === 429 || r.status >= 500) { last = model + ": " + r.status; await sleep(4000 * (attempt + 1)); continue; }
      const j = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(`${model}: ${r.status} ${(j.error && j.error.message) || ""}`);
      const part = ((((j.candidates || [])[0] || {}).content || {}).parts || []).find((p) => p.inlineData || p.inline_data);
      if (part) return Buffer.from((part.inlineData || part.inline_data).data, "base64");
      last = model + ": לא חזרה תמונה";
    }
  }
  throw new Error(last);
}

/* שחור על לבן → צורה לבנה על שקוף, חתוכה וממורכזת עם שוליים קבועים */
async function toMask(buf) {
  const S = 512;
  const { data, info } = await sharp(buf).resize(S, S, { fit: "contain", background: "#fff" }).flatten({ background: "#fff" }).greyscale().raw().toBuffer({ resolveWithObject: true });
  const out = Buffer.alloc(info.width * info.height * 4);
  for (let i = 0; i < info.width * info.height; i++) {
    const a = Math.max(0, Math.min(255, Math.round((255 - data[i] - 24) * 1.18)));
    out[i * 4] = out[i * 4 + 1] = out[i * 4 + 2] = 255; out[i * 4 + 3] = a;
  }
  const trimmed = await sharp(out, { raw: { width: info.width, height: info.height, channels: 4 } }).trim({ threshold: 1 }).toBuffer({ resolveWithObject: true }).catch(() => null);
  const src = trimmed ? sharp(trimmed.data, { raw: { width: trimmed.info.width, height: trimmed.info.height, channels: 4 } }) : sharp(out, { raw: { width: info.width, height: info.height, channels: 4 } });
  return src.resize(168, 168, { fit: "contain", background: { r: 255, g: 255, b: 255, alpha: 0 } })
    .extend({ top: 12, bottom: 12, left: 12, right: 12, background: { r: 255, g: 255, b: 255, alpha: 0 } })
    .webp({ lossless: true }).toBuffer();
}

let ok = 0, fail = 0;
for (const k of keys) {
  const file = path.join(OUT, k + ".webp");
  if (fs.existsSync(file) && !process.env.FORCE) { ok++; continue; }
  try {
    const img = await generate(STYLE.replace("{S}", SUBJECTS[k]));
    fs.writeFileSync(file, await toMask(img));
    ok++; console.log("✓", k);
  } catch (e) { fail++; console.log("✗", k, String(e.message || e).slice(0, 160)); }
  await sleep(700);
}

/* רשימת האייקונים הקיימים, כדי שהאתר יידע לאילו פריטים יש אייקון מלא (לשאר נשאר האיור) */
const have = fs.readdirSync(OUT).filter((f) => f.endsWith(".webp")).map((f) => f.slice(0, -5)).sort();
fs.writeFileSync(path.resolve("assets/js/icon-set.js"), `/* נוצר אוטומטית ע"י scripts/gen-icons.mjs */\n(window.Tamara = window.Tamara || {}).SOLID_ICONS = ${JSON.stringify(Object.fromEntries(have.map((k) => [k, 1])))};\n`);
console.log(`\nנוצרו/קיימים: ${ok} · נכשלו: ${fail} · סה"כ בסט: ${have.length}`);
