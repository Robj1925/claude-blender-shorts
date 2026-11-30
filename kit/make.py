"""Run the steps for one story.

usage: python3 kit/make.py <slug> <step>
  voice    story.json -> out/<slug>/voice.wav + timings.json
  stills   check frames for every shot -> out/<slug>/contact.jpg   (look at it before you render)
           stills 12.5,13.0,13.5 = frames at those seconds
  preview  half size render + captions + sound -> out/<slug>/preview.mp4
  final    full 1080x1920 render -> out/<slug>/<slug>.mp4
  all      voice, stills, final
"""
import os, sys, subprocess, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, find_blender, venv_python


def run(cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    text = r.stdout + r.stderr
    bad = [l for l in text.splitlines() if ("Traceback" in l or "Error" in l or l.startswith("  File ") or "NLA FAIL" in l or "no such sound" in l)
           and "Missing image" not in l and "does not exist" not in l]
    if bad:
        print("\n".join(bad[-25:]))
    for l in text.splitlines():
        if l.startswith(("voice:", "final:", "  ")) and "File" not in l or l.endswith("contact.jpg") or "contact.jpg" in l:
            print(l)
    if r.returncode or any("Traceback" in l for l in bad):
        sys.exit(1)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    slug, step = sys.argv[1], sys.argv[2]
    sdir = os.path.join(ROOT, "stories", slug)
    out = os.path.join(ROOT, "out", slug)
    py, bl = venv_python(), find_blender()
    if not bl:
        sys.exit("Blender not found. Run python3 kit/setup.py")
    scene = [bl, "-b", "-P", os.path.join(sdir, "scene.py"), "--"]
    if step in ("voice", "all"):
        run([py, os.path.join(ROOT, "kit", "voice.py"), os.path.join(sdir, "story.json")])
    if step in ("stills", "all"):
        run(scene + ["stills"] + sys.argv[3:5])
        run([py, os.path.join(ROOT, "kit", "sheet.py"), slug])
    if step in ("preview", "final", "all"):
        shutil.rmtree(os.path.join(out, "frames"), ignore_errors=True)
        run(scene + ["render", "50" if step == "preview" else "100"])
        dst = os.path.join(out, "preview.mp4" if step == "preview" else f"{slug}.mp4")
        run([py, os.path.join(ROOT, "kit", "finish.py"), slug, "--out", dst])


if __name__ == "__main__":
    main()
