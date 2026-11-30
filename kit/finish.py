"""frames + voice + sounds + captions -> final.mp4

usage: .venv/bin/python kit/finish.py <slug> [--frames DIR] [--out FILE] [--no-captions]
Captions: 1 to 3 words, white with a black outline, a small pop on each change. Shout lines are yellow capitals.
"""
import json, os, sys, subprocess, glob, re, argparse
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000


def captions(words, max_words=3, max_chars=16):
    out, cur = [], []
    def flush():
        if cur:
            out.append({"text": " ".join(w["w"] for w in cur), "s": cur[0]["s"], "e": cur[-1]["e"], "shout": cur[0]["shout"], "line": cur[0]["line"]})
            cur.clear()
    for w in words:
        if cur and (w["line"] != cur[0]["line"] or len(cur) >= max_words or len(" ".join(x["w"] for x in cur)) + len(w["w"]) + 1 > max_chars):
            flush()
        cur.append(w)
        if w["w"][-1] in ".,!?;:":
            flush()
    flush()
    for a, b in zip(out, out[1:]):                    # hold until the next caption of the same line
        a["e"] = b["s"] if b["line"] == a["line"] else a["e"] + 0.12
    out[-1]["e"] += 0.3
    return out


def cap_image(text, shout, W, H):
    size = int(W * (0.092 if shout else 0.074))
    font = ImageFont.truetype(os.path.join(ROOT, "assets/fonts/Montserrat.ttf"), size)
    try:
        font.set_variation_by_name("ExtraBold")
    except Exception:
        pass
    text = text.upper() if shout else text
    text = text.rstrip(",")
    im = Image.new("RGBA", (W, int(size * 1.9)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((W // 2, im.height // 2), text, font=font, anchor="mm", fill=(255, 226, 64, 255) if shout else (255, 255, 255, 255),
           stroke_width=max(4, size // 9), stroke_fill=(0, 0, 0, 255))
    return im


def mix(slug, out):
    tm = json.load(open(os.path.join(out, "timings.json")))
    ev = json.load(open(os.path.join(out, "events.json")))
    v48 = os.path.join(out, "voice48.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(out, "voice.wav"), "-ar", str(SR), "-ac", "2", v48], check=True)
    voice, _ = sf.read(v48, dtype="float32")
    n = int(tm["duration"] * SR) + SR
    bus = np.zeros((n, 2), dtype=np.float32)
    bus[: len(voice)] += voice[:n]
    idx = json.load(open(os.path.join(ROOT, "assets/sfx/index.json")))
    cache, missing = {}, set()
    for e in ev["events"]:
        k = idx.get(e["sfx"])
        if not k:
            missing.add(e["sfx"])
            continue
        if e["sfx"] not in cache:
            a, sr = sf.read(os.path.join(ROOT, "assets/sfx", k["file"]), dtype="float32", always_2d=True)
            if a.shape[1] == 1:
                a = np.repeat(a, 2, axis=1)
            if sr != SR:
                x = np.linspace(0, len(a) - 1, int(len(a) * SR / sr))
                a = np.stack([np.interp(x, np.arange(len(a)), a[:, c]) for c in (0, 1)], axis=1).astype(np.float32)
            cache[e["sfx"]] = a / (np.abs(a).max() + 1e-6)
        a = cache[e["sfx"]] * (10 ** ((-13.0 + e.get("gain", 0.0)) / 20))
        i = max(int((e["t"] - k["sync"]) * SR), 0)
        j = min(i + len(a), n)
        bus[i:j] += a[: j - i]
    if missing:
        print("no such sound (skipped):", ", ".join(sorted(missing)), "| have:", ", ".join(sorted(idx)))
    bus = np.tanh(bus * 1.0)
    p = os.path.join(out, "mix.wav")
    sf.write(p, bus[: int(tm["duration"] * SR)], SR)
    return p, tm, ev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug"); ap.add_argument("--frames"); ap.add_argument("--out"); ap.add_argument("--no-captions", action="store_true")
    ap.add_argument("--cap-y", type=float, default=0.665)
    a = ap.parse_args()
    out = os.path.join(ROOT, "out", a.slug)
    audio, tm, ev = mix(a.slug, out)
    frames = sorted(glob.glob(os.path.join(a.frames or os.path.join(out, "frames"), "f_*.jpg")))
    if not frames:
        sys.exit("no frames: render first")
    fps = ev["fps"]
    W, H = Image.open(frames[0]).size
    W2, H2 = W - W % 2, H - H % 2
    caps = [] if a.no_captions else captions(tm["words"])
    imgs = {}
    dst = a.out or os.path.join(out, f"{a.slug}.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W2}x{H2}", "-r", str(fps), "-i", "-",
                           "-i", audio, "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", dst], stdin=subprocess.PIPE)
    first = int(re.search(r"f_(\d+)", frames[0]).group(1))
    for f in frames:
        t = (int(re.search(r"f_(\d+)", f).group(1)) - 1) / fps
        im = Image.open(f).convert("RGB")
        for i, c in enumerate(caps):
            if c["s"] <= t < c["e"]:
                if i not in imgs:
                    imgs[i] = cap_image(c["text"], c["shout"], W, H)
                ci = imgs[i]
                k = min((t - c["s"]) * fps / 3.0, 1.0)             # 3 frame pop
                sc = 0.86 + 0.14 * k + (0.05 * (1 - abs(2 * k - 1)) if k < 1 else 0)
                if sc != 1.0:
                    ci = ci.resize((int(ci.width * sc), int(ci.height * sc)), Image.LANCZOS)
                im.paste(ci, ((W - ci.width) // 2, int(H * a.cap_y) - ci.height // 2), ci)
                break
        if (W2, H2) != (W, H):
            im = im.crop((0, 0, W2, H2))
        ff.stdin.write(im.tobytes())
    ff.stdin.close()
    ff.wait()
    print("final:", dst, f"{len(frames)} frames, {len(caps)} captions")


if __name__ == "__main__":
    main()
