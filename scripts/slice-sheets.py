"""חיתוך דפי האייקונים (sheet-N.png + sheets.json מ־scripts/icon-sheets.py) לאייקונים בודדים
   ל־assets/icons/line/<key>.webp: צורה שחורה על שקוף, 128px, אותו קנה מידה לכולם (עובי קו אחיד).
   הרצה:  python3 scripts/slice-sheets.py <תיקייה עם sheet-1.png ... ו-sheets.json>   (צריך Pillow ו-numpy)"""
import json, os, sys
from PIL import Image, ImageFilter
import numpy as np

src = sys.argv[1] if len(sys.argv) > 1 else "tamara-icons-out"
sheets = json.load(open(os.path.join(src, "sheets.json")))
out = "assets/icons/line"; os.makedirs(out, exist_ok=True)
SIZE, PAD, GROW = 128, 0.06, 1   # יעד, שוליים, עיבוי קו (1 = בלי עיבוי: הקו המקורי של הציור)
for si, keys in enumerate(sheets, 1):
    im = Image.open(os.path.join(src, f"sheet-{si}.png")).convert("RGBA"); W, H = im.size
    a = np.array(im)[:, :, 3]; cols = 7; cw, ch = W / cols, H / cols
    for i, k in enumerate(keys):
        r, c = divmod(i, cols)
        x0, y0, x1, y1 = int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch)
        ys, xs = np.where(a[y0:y1, x0:x1] > 40)
        if not len(xs): print("empty:", k); continue
        cx, cy = x0 + (xs.min() + xs.max()) / 2, y0 + (ys.min() + ys.max()) / 2
        side = max(xs.max() - xs.min(), ys.max() - ys.min()) * (1 + 2 * PAD) + GROW
        box = (int(cx - side / 2), int(cy - side / 2), int(cx + side / 2), int(cy + side / 2))
        crop = im.crop(box); m = Image.new("L", im.size, 0); m.paste(255, (x0, y0, x1, y1))
        al = Image.fromarray(np.minimum(np.array(crop)[:, :, 3], np.array(m.crop(box)))).filter(ImageFilter.MaxFilter(GROW))
        arr = np.zeros((al.size[1], al.size[0], 4), np.uint8); arr[:, :, 3] = np.array(al)
        Image.fromarray(arr).resize((SIZE, SIZE), Image.LANCZOS).save(os.path.join(out, f"{k}.webp"), "WEBP", lossless=True, method=6)
import hashlib
keys = sorted(f[:-5] for f in os.listdir(out) if f.endswith(".webp"))
ver = hashlib.sha1(b"".join(open(os.path.join(out, k + ".webp"), "rb").read() for k in keys)).hexdigest()[:8]  # גרסה לשבירת מטמון בדפדפן
open("assets/js/icon-set.js", "w").write("/* אייקוני הקו של האתר (assets/icons/line/<key>.webp, נצבעים ב־CSS). נוצר מ־scripts/slice-sheets.py */\n(window.Tamara = window.Tamara || {}).ICON_KEYS = " + json.dumps({k: 1 for k in keys}, separators=(",", ":")) + ";\nwindow.Tamara.ICON_VER = \"" + ver + "\";\n")
print(len(keys), "icons")
