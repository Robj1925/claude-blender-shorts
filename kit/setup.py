"""One-time setup: checks Blender, makes .venv, downloads the free character packs and the voice model.

usage: python3 kit/setup.py
Everything it downloads is free: Quaternius Universal Base Characters and Universal Animation Library (CC0),
Kokoro voice model (Apache 2.0). About 520 MB in total.
"""
import os, sys, subprocess, json, re, zipfile, urllib.request, urllib.parse, http.cookiejar, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, find_blender, venv_python

PACKS = {
    "base": ("universal-base-characters", "Universal Base Characters[Standard]/Base Characters"),
    "anim": ("universal-animation-library", "Universal Animation Library[Standard]/Unreal-Godot/UAL1_Standard.glb"),
}
VOICE = {
    "kokoro-v1.0.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx",
    "voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
}
UA = {"User-Agent": "Mozilla/5.0"}


def fetch(url, dst):
    print("  downloading", os.path.basename(dst))
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA)) as r, open(dst + ".part", "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    os.replace(dst + ".part", dst)


def itch_zip(game, dst):
    """Free download from the pack's itch.io page (the same file as the 'No thanks, just take me to the downloads' link)."""
    base = f"https://quaternius.itch.io/{game}"
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    op.addheaders = list(UA.items())
    page_url = json.load(op.open(urllib.request.Request(base + "/download_url", data=b"")))["url"]
    html = op.open(page_url).read().decode("utf-8", "replace")
    csrf = re.search(r'name="csrf_token" value="([^"]+)"', html)
    ups = re.findall(r'data-upload_id="(\d+)".*?<strong[^>]*title="([^"]+)"', html, flags=re.S)
    uid = next((u for u, n in ups if "Standard" in n), ups[0][0] if ups else None)
    if not uid:
        raise RuntimeError("no download found on the page")
    data = urllib.parse.urlencode({"csrf_token": csrf.group(1) if csrf else ""}).encode()
    req = urllib.request.Request(f"{base}/file/{uid}?source=game_download", data=data, headers={"Referer": page_url, "X-Requested-With": "XMLHttpRequest"})
    url = json.load(op.open(req))["url"]
    fetch(url, dst)


def main():
    ok = True
    b = find_blender()
    print("Blender:", b or "NOT FOUND. Install it from https://www.blender.org/download/ (free), then run setup again.")
    ok &= bool(b)

    if not os.path.exists(os.path.join(ROOT, ".venv")):
        print("Python environment: creating .venv")
        subprocess.run([sys.executable, "-m", "venv", os.path.join(ROOT, ".venv")], check=True)
    py = venv_python()
    r = subprocess.run([py, "-c", "import kokoro_onnx, soundfile, numpy, PIL"], capture_output=True)
    if r.returncode:
        print("Python environment: installing packages")
        subprocess.run([py, "-m", "pip", "install", "-q", "-r", os.path.join(ROOT, "requirements.txt")], check=True)
    print("Python environment: ok")

    for key, (game, probe) in PACKS.items():
        d = os.path.join(ROOT, "assets", "packs", key)
        if os.path.exists(os.path.join(d, probe)):
            print(f"Pack {key}: ok")
            continue
        os.makedirs(d, exist_ok=True)
        z = os.path.join(d, "pack.zip")
        inc = [f for f in os.listdir(os.path.join(ROOT, "assets", "incoming")) if f.lower().endswith(".zip")] if os.path.isdir(os.path.join(ROOT, "assets", "incoming")) else []
        want = "Base Characters" if key == "base" else "Animation Library"
        hand = next((os.path.join(ROOT, "assets", "incoming", f) for f in inc if want.lower() in f.lower()), None)
        try:
            if hand:
                shutil.copy(hand, z)
            else:
                itch_zip(game, z)
            with zipfile.ZipFile(z) as f:
                f.extractall(d)
            os.remove(z)
            print(f"Pack {key}: ok")
        except Exception as e:
            ok = False
            print(f"Pack {key}: download failed ({e}).\n  Open https://quaternius.itch.io/{game} , click Download, then 'No thanks, just take me to the downloads',\n"
                  f"  put the [Standard] zip in assets/incoming/ and run setup again.")

    vd = os.path.join(ROOT, "assets", "voice")
    os.makedirs(vd, exist_ok=True)
    for name, url in VOICE.items():
        if not os.path.exists(os.path.join(vd, name)):
            fetch(url, os.path.join(vd, name))
    print("Voice model: ok")
    print("\nSetup done. Try:  python3 kit/make.py fence preview" if ok else "\nSetup is NOT complete. Fix the lines above and run it again.")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
