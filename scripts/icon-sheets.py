# -*- coding: utf-8 -*-
"""
Tamara - icon sheets with Nano Banana 3 (gemini-nano-banana-3)

Creates 3 transparent PNG sheets (sheet-1.png, sheet-2.png, sheet-3.png) with all site icons
in one consistent line style. Send the PNGs to Claude - he cuts and connects them to the site.

How to run (Python 3.8+, no extra installs):
  1. Paste your key in API_KEY below (or set the environment variable GEMINI_API_KEY).
  2. In a terminal, in the folder of this file:   python tamara_icon_sheets.py
     Options:  python tamara_icon_sheets.py 4K      -> higher resolution (costs more)
               python tamara_icon_sheets.py 2K 3    -> only sheet 3 (if one sheet came out badly)
  3. Images are saved in the folder "tamara-icons-out" next to this file.

IMPORTANT: after pasting the key, do not share this file or upload it to GitHub. Send only the images.
"""
import base64, json, math, os, sys, time, urllib.request, urllib.error

API_KEY = os.environ.get("GEMINI_API_KEY") or "PASTE_YOUR_KEY_HERE"
MODEL = "gemini-nano-banana-3"
SIZE = (sys.argv[1] if len(sys.argv) > 1 else "2K").upper()   # 2K (recommended) or 4K
ONLY = int(sys.argv[2]) if len(sys.argv) > 2 else 0              # 0 = all sheets

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

if not API_KEY or API_KEY.startswith("PASTE_"):
    print("Missing key: paste it in the API_KEY line at the top of this file.")
    sys.exit(1)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tamara-icons-out")
os.makedirs(OUT, exist_ok=True)

# Your style reference (sent with every sheet so all 3 come out the same)
STYLE_REF = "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"

# All site icons, split into 3 sheets. Order here = order in the grid (left to right, top to bottom)
SHEETS = [
 [
  {
   "key": "am-ac",
   "what": "air conditioner unit with airflow lines"
  },
  {
   "key": "am-accessible",
   "what": "wheelchair accessibility symbol"
  },
  {
   "key": "am-balcony",
   "what": "balcony with railing"
  },
  {
   "key": "am-bbq",
   "what": "barbecue grill"
  },
  {
   "key": "am-beach_near",
   "what": "beach umbrella with waves"
  },
  {
   "key": "am-breakfast",
   "what": "coffee cup with croissant"
  },
  {
   "key": "am-chef",
   "what": "chef hat"
  },
  {
   "key": "am-design",
   "what": "designer armchair with a sparkle"
  },
  {
   "key": "am-espresso",
   "what": "espresso machine"
  },
  {
   "key": "am-events",
   "what": "party balloons"
  },
  {
   "key": "am-fenced_pool",
   "what": "swimming pool with a safety fence"
  },
  {
   "key": "am-fireplace",
   "what": "fireplace with flame"
  },
  {
   "key": "am-garden",
   "what": "tree on a lawn"
  },
  {
   "key": "am-heated_pool",
   "what": "swimming pool with heat waves"
  },
  {
   "key": "am-indoor_pool",
   "what": "pool under a roof"
  },
  {
   "key": "am-jacuzzi",
   "what": "hot tub with bubbles"
  },
  {
   "key": "am-jacuzzi_room",
   "what": "bathtub with bubbles"
  },
  {
   "key": "am-karaoke",
   "what": "microphone"
  },
  {
   "key": "am-kids",
   "what": "playground slide"
  },
  {
   "key": "am-kids_pool",
   "what": "small kids pool with a rubber duck"
  },
  {
   "key": "am-kids_room",
   "what": "child bed with a teddy bear"
  },
  {
   "key": "am-kitchen",
   "what": "cooking pot on a stove"
  },
  {
   "key": "am-kosher",
   "what": "kosher certificate badge"
  },
  {
   "key": "am-mamad",
   "what": "shield with a house (safe room)"
  },
  {
   "key": "am-mamad_host",
   "what": "shield with a house and a person"
  },
  {
   "key": "am-outdoor_shower",
   "what": "outdoor shower head with water drops"
  },
  {
   "key": "am-parking",
   "what": "parking P sign"
  },
  {
   "key": "am-pets",
   "what": "dog paw print"
  },
  {
   "key": "am-pingpong",
   "what": "ping pong paddle and ball"
  },
  {
   "key": "am-plata",
   "what": "Shabbat hot plate with a covered pot"
  },
  {
   "key": "am-private_pool",
   "what": "swimming pool with ladder"
  },
  {
   "key": "am-romantic",
   "what": "two hearts"
  },
  {
   "key": "am-sauna",
   "what": "sauna bucket with steam"
  },
  {
   "key": "am-secluded",
   "what": "single cabin among trees"
  },
  {
   "key": "am-shabbat",
   "what": "two Shabbat candles"
  },
  {
   "key": "am-shared_pool",
   "what": "swimming pool with two people icons"
  },
  {
   "key": "am-shelter",
   "what": "bunker shelter door"
  },
  {
   "key": "am-smart_tv",
   "what": "flat television"
  },
  {
   "key": "am-snooker",
   "what": "billiard ball and cue"
  },
  {
   "key": "am-spa",
   "what": "lotus flower"
  },
  {
   "key": "am-stone",
   "what": "stone brick wall"
  },
  {
   "key": "am-synagogue_near",
   "what": "synagogue building with Star of David"
  },
  {
   "key": "am-trails_near",
   "what": "hiking boot"
  },
  {
   "key": "am-urn",
   "what": "hot water urn with tap"
  }
 ],
 [
  {
   "key": "am-view",
   "what": "mountains with sun"
  },
  {
   "key": "am-wifi",
   "what": "wifi signal"
  },
  {
   "key": "am-winery_near",
   "what": "wine glass and grapes"
  },
  {
   "key": "area-all",
   "what": "map of Israel outline with a location pin"
  },
  {
   "key": "area-center",
   "what": "city skyline with a small house"
  },
  {
   "key": "area-north",
   "what": "green hills with a tree"
  },
  {
   "key": "area-south",
   "what": "desert dunes with a palm tree and sun"
  },
  {
   "key": "aud-bachelor",
   "what": "party popper"
  },
  {
   "key": "aud-couples",
   "what": "two people with a heart"
  },
  {
   "key": "aud-families",
   "what": "parents with a child"
  },
  {
   "key": "aud-friends",
   "what": "three friends"
  },
  {
   "key": "aud-groups",
   "what": "group of people"
  },
  {
   "key": "aud-honeymoon",
   "what": "two rings with a heart"
  },
  {
   "key": "aud-religious",
   "what": "kiddush cup"
  },
  {
   "key": "ben-evacuees",
   "what": "house with a heart"
  },
  {
   "key": "ben-reservists",
   "what": "military beret"
  },
  {
   "key": "ben-seniors",
   "what": "older person with a cane"
  },
  {
   "key": "ben-soldiers",
   "what": "military helmet"
  },
  {
   "key": "ben-students",
   "what": "graduation cap"
  },
  {
   "key": "deals",
   "what": "price tag with percent"
  },
  {
   "key": "direct",
   "what": "chat bubble"
  },
  {
   "key": "explore",
   "what": "compass"
  },
  {
   "key": "fact-baths",
   "what": "shower"
  },
  {
   "key": "fact-bedrooms",
   "what": "double bed"
  },
  {
   "key": "fact-beds",
   "what": "single bed"
  },
  {
   "key": "fact-checkin",
   "what": "key"
  },
  {
   "key": "fact-checkout",
   "what": "door with arrow out"
  },
  {
   "key": "fact-guests",
   "what": "two people"
  },
  {
   "key": "fact-minnights",
   "what": "moon with calendar"
  },
  {
   "key": "fact-units",
   "what": "row of small houses"
  },
  {
   "key": "favorites",
   "what": "heart"
  },
  {
   "key": "grp-access",
   "what": "wheelchair with a ramp"
  },
  {
   "key": "grp-food",
   "what": "plate with fork and knife"
  },
  {
   "key": "grp-fun",
   "what": "game controller and a balloon"
  },
  {
   "key": "grp-inside",
   "what": "sofa inside a house"
  },
  {
   "key": "grp-nearby",
   "what": "location pin with a path"
  },
  {
   "key": "grp-outside",
   "what": "garden gate with a tree"
  },
  {
   "key": "grp-safety",
   "what": "shield with a check mark"
  },
  {
   "key": "grp-vibe",
   "what": "sparkles with a candle"
  },
  {
   "key": "grp-water",
   "what": "water waves with a drop"
  },
  {
   "key": "join",
   "what": "house with plus sign"
  },
  {
   "key": "lastminute",
   "what": "stopwatch with lightning"
  },
  {
   "key": "magazine",
   "what": "open magazine"
  },
  {
   "key": "newsletter",
   "what": "envelope"
  }
 ],
 [
  {
   "key": "nosmoke",
   "what": "no smoking sign"
  },
  {
   "key": "party",
   "what": "music note"
  },
  {
   "key": "place-attraction",
   "what": "ferris wheel"
  },
  {
   "key": "place-history",
   "what": "ancient columns"
  },
  {
   "key": "place-nature",
   "what": "mountain with tree"
  },
  {
   "key": "place-restaurant",
   "what": "fork and knife"
  },
  {
   "key": "place-spa",
   "what": "massage stones with leaf"
  },
  {
   "key": "place-view",
   "what": "binoculars"
  },
  {
   "key": "place-water",
   "what": "water drop"
  },
  {
   "key": "place-winery",
   "what": "wine bottle and glass"
  },
  {
   "key": "quiet",
   "what": "moon and stars"
  },
  {
   "key": "recent",
   "what": "clock with back arrow"
  },
  {
   "key": "region-carmel",
   "what": "mountain ridge by the sea with a lighthouse"
  },
  {
   "key": "region-dead-sea",
   "what": "salt formations by calm water"
  },
  {
   "key": "region-eilat",
   "what": "palm tree by the sea with a fish"
  },
  {
   "key": "region-galil-elyon",
   "what": "high mountain peaks with clouds"
  },
  {
   "key": "region-galil-maaravi",
   "what": "olive tree on rolling hills"
  },
  {
   "key": "region-golan",
   "what": "volcanic hill with a vineyard row"
  },
  {
   "key": "region-jerusalem",
   "what": "old city wall with a dome"
  },
  {
   "key": "region-kinneret",
   "what": "lake with a small boat"
  },
  {
   "key": "region-negev",
   "what": "desert crater with a cactus"
  },
  {
   "key": "rev-breakfast",
   "what": "plate with egg"
  },
  {
   "key": "rev-clean",
   "what": "sparkling spray bottle"
  },
  {
   "key": "rev-facilities",
   "what": "toolbox"
  },
  {
   "key": "rev-host",
   "what": "hand holding a heart"
  },
  {
   "key": "rev-maintain",
   "what": "wrench"
  },
  {
   "key": "rev-privacy",
   "what": "closed eye"
  },
  {
   "key": "rev-treats",
   "what": "gift box"
  },
  {
   "key": "rev-value",
   "what": "coins"
  },
  {
   "key": "support",
   "what": "headset"
  },
  {
   "key": "tonight",
   "what": "crescent moon"
  },
  {
   "key": "type-all",
   "what": "grid of four squares"
  },
  {
   "key": "type-apartment",
   "what": "apartment building"
  },
  {
   "key": "type-boutique",
   "what": "boutique hotel facade with awning"
  },
  {
   "key": "type-cabin",
   "what": "wooden log cabin"
  },
  {
   "key": "type-cave",
   "what": "cave entrance"
  },
  {
   "key": "type-compound",
   "what": "several houses together"
  },
  {
   "key": "type-loft",
   "what": "loft window with stairs"
  },
  {
   "key": "type-suite",
   "what": "bed with a star"
  },
  {
   "key": "type-villa",
   "what": "villa with a pool"
  },
  {
   "key": "type-zimmer",
   "what": "small cottage with chimney"
  },
  {
   "key": "verified",
   "what": "badge with check mark"
  },
  {
   "key": "weekend",
   "what": "calendar"
  }
 ]
]


def prompt(items):
    cols = math.ceil(math.sqrt(len(items)))
    rows = math.ceil(len(items) / cols)
    lines = [
        f"Create one icon sheet: a precise grid of {cols} columns x {rows} rows of equal square cells, on a fully transparent background.",
        "Each cell contains exactly ONE icon, centered in its cell, all icons the same visual size (about 68% of the cell), with clear empty space between neighbours so they can be cut apart.",
        "Fill the cells in reading order: left to right, then the next row, top to bottom (do NOT mirror the order). Subjects, in order:",
        "\n".join(f"{i + 1}. {it['what']}" for i, it in enumerate(items)),
    ]
    if len(items) < cols * rows:
        lines.append(f"Leave the remaining {cols * rows - len(items)} cell(s) at the end completely empty.")
    lines += [
        "STYLE: match the attached reference icons exactly - minimal outline line icons, one uniform medium stroke weight with rounded caps and rounded joins, simple friendly geometric shapes, small playful details, open shapes, consistent level of detail across all icons.",
        "No fills, no shading, no gradients, no shadows, no 3D, no color: every line is solid pure black (#000000) on transparency.",
        "No text, no letters, no numbers, no labels, no cell borders, no grid lines, no frames.",
    ]
    return "\n".join(lines)


def find_image(o):
    if isinstance(o, dict):
        d = o.get("data")
        mt = o.get("mime_type") or o.get("mimeType") or "image/"
        if isinstance(d, str) and len(d) > 1000 and str(mt).startswith("image/"):
            return d
        for v in o.values():
            r = find_image(v)
            if r:
                return r
    elif isinstance(o, list):
        for v in o:
            r = find_image(v)
            if r:
                return r
    return None


def make_sheet(n, items):
    body = {
        "model": MODEL,
        "input": [
            {"type": "text", "text": prompt(items)},
            {"type": "image", "mime_type": "image/png", "data": STYLE_REF},
        ],
        "response_format": {"type": "image", "background": "transparent", "mime_type": "image/png", "aspect_ratio": "1:1", "image_size": SIZE},
    }
    data = json.dumps(body).encode("utf-8")
    for attempt in range(1, 5):
        req = urllib.request.Request(
            "https://generativelanguage.googleapis.com/v1beta/interactions",
            data=data, method="POST",
            headers={"Content-Type": "application/json", "x-goog-api-key": API_KEY, "Api-Revision": "2026-05-20"},
        )
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                res = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:500]
            if e.code == 429 or e.code >= 500:
                print(f"  ... sheet {n}: server busy ({e.code}), retrying")
                time.sleep(5 * attempt)
                continue
            raise RuntimeError(f"sheet {n}: error {e.code}: {msg}")
        except (urllib.error.URLError, TimeoutError) as e:
            print(f"  ... sheet {n}: network problem ({e}), retrying")
            time.sleep(5 * attempt)
            continue
        img = find_image(res)
        if not img:
            print(f"  ... sheet {n}: no image returned, retrying")
            time.sleep(2)
            continue
        path = os.path.join(OUT, f"sheet-{n}.png")
        with open(path, "wb") as f:
            f.write(base64.b64decode(img))
        print(f"OK  sheet {n}: {len(items)} icons -> {path}")
        return
    raise RuntimeError(f"sheet {n}: failed after several attempts")


with open(os.path.join(OUT, "sheets.json"), "w", encoding="utf-8") as f:
    json.dump([[x["key"] for x in s] for s in SHEETS], f, indent=1)

for i, items in enumerate(SHEETS):
    if ONLY and ONLY != i + 1:
        continue
    print(f"Creating sheet {i + 1} of {len(SHEETS)} ({len(items)} icons, {SIZE})...")
    try:
        make_sheet(i + 1, items)
    except Exception as e:
        print("FAILED " + str(e))

print("\nDone. Send Claude the PNG files from the folder tamara-icons-out.")
