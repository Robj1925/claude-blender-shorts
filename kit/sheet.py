"""Contact sheet of out/<slug>/stills -> out/<slug>/contact.jpg. Claude reads it to check its own work.
Each still shows its time and the caption that is on screen at that time, at the place where the final puts it."""
import sys, glob, os, json
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import captions, cap_image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
slug = sys.argv[1]
cols = int(sys.argv[2]) if len(sys.argv) > 2 else 8
out = os.path.join(ROOT, "out", slug)
fs = sorted(glob.glob(os.path.join(out, "stills", "*.jpg")))
caps = captions(json.load(open(os.path.join(out, "timings.json")))["words"]) if os.path.exists(os.path.join(out, "timings.json")) else []
w, h = Image.open(fs[0]).size
rows = (len(fs) + cols - 1) // cols
sh = Image.new("RGB", (cols * w, rows * h), "black")
d = ImageDraw.Draw(sh)
try:
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
except Exception:
    font = ImageFont.load_default()
for i, f in enumerate(fs):
    x, y = (i % cols) * w, (i // cols) * h
    im = Image.open(f).convert("RGB")
    t = float(os.path.basename(f)[:-4])
    c = next((c for c in caps if c["s"] <= t < c["e"]), None)
    if c:
        ci = cap_image(c["text"], c["shout"], w, h)
        im.paste(ci, (0, int(h * 0.665) - ci.height // 2), ci)
    sh.paste(im, (x, y))
    d.rectangle([x, y, x + 78, y + 26], fill="black")
    d.text((x + 4, y + 2), f"{t:.2f}", fill="yellow", font=font)
dst = os.path.join(out, "contact.jpg")
sh.save(dst, quality=85)
print(dst, sh.size, len(fs))
