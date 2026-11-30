"""story.json -> voice.wav + timings.json (line and word times). Local Kokoro voice, no API key.

usage: .venv/bin/python kit/voice.py stories/<slug>/story.json
A file stories/<slug>/voice/<n>.wav (your own recording of line n, 1-based) replaces the generated line.
"""
import json, os, sys, re
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 24000


def trim(a, thresh=0.012, pad=0.03):
    idx = np.where(np.abs(a) > thresh)[0]
    if len(idx) == 0:
        return a
    p = int(pad * SR)
    return a[max(idx[0] - p, 0): idx[-1] + p]


def word_times(text, start, dur):
    """Spread the words of one line over its duration by length; commas and stops get a pause."""
    words = text.split()
    w = []
    for x in words:
        core = re.sub(r"[^A-Za-z0-9']", "", x)
        w.append(len(core) + 1.5 + (2.5 if x[-1] in ",;:" else 0))
    tot = sum(w)
    out, t = [], start
    for x, k in zip(words, w):
        d = dur * k / tot
        pause = d * (2.5 / k) if x[-1] in ",;:" else 0
        out.append({"w": x, "s": round(t, 3), "e": round(t + d - pause, 3)})
        t += d
    return out


def main(story_path):
    story = json.load(open(story_path))
    sdir = os.path.dirname(os.path.abspath(story_path))
    out = os.path.join(ROOT, "out", story["slug"])
    os.makedirs(out, exist_ok=True)
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(ROOT, "assets/voice/kokoro-v1.0.onnx"), os.path.join(ROOT, "assets/voice/voices-v1.0.bin"))
    gap = story.get("gap", 0.12)
    audio, lines, words, t = [np.zeros(int(0.15 * SR), dtype=np.float32)], [], [], 0.15
    for i, ln in enumerate(story["lines"], 1):
        own = os.path.join(sdir, "voice", f"{i}.wav")
        if os.path.exists(own):
            a, sr = sf.read(own, dtype="float32")
            a = a.mean(axis=1) if a.ndim > 1 else a
            if sr != SR:
                a = np.interp(np.linspace(0, len(a), int(len(a) * SR / sr), endpoint=False), np.arange(len(a)), a).astype(np.float32)
        else:
            speed = story.get("speed", 1.0) * (1.12 if ln.get("shout") else 1.0)
            a, sr = k.create(ln["text"], voice=ln.get("voice", story.get("voice", "am_michael")), speed=speed, lang="en-us")
            a = a.astype(np.float32)
        a = trim(a)
        a = a / (np.abs(a).max() + 1e-6) * (0.95 if ln.get("shout") else 0.7)
        dur = len(a) / SR
        lines.append({"n": i, "text": ln["text"], "s": round(t, 3), "e": round(t + dur, 3), **{k2: v for k2, v in ln.items() if k2 != "text"}})
        words += [dict(x, line=i, shout=bool(ln.get("shout"))) for x in word_times(ln["text"], t + 0.03, dur - 0.06)]
        g = ln.get("gap", gap)
        audio += [a, np.zeros(int(g * SR), dtype=np.float32)]
        t += dur + g
    tail = story.get("tail", 0.9)
    audio.append(np.zeros(int(tail * SR), dtype=np.float32))
    total = t + tail
    sf.write(os.path.join(out, "voice.wav"), np.concatenate(audio), SR)
    json.dump({"duration": round(total, 3), "lines": lines, "words": words}, open(os.path.join(out, "timings.json"), "w"), indent=1)
    print(f"voice: {total:.1f} s, {len(words)} words -> {out}/voice.wav")
    for l in lines:
        print(f"  {l['n']:2d} {l['s']:6.2f} {l['e']:6.2f}  {l['text']}")


if __name__ == "__main__":
    main(sys.argv[1])
