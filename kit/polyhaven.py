"""Download free CC0 assets from Poly Haven (no account, no key) into assets/polyhaven/.

usage: python3 kit/polyhaven.py hdri studio_small_08 [2k]
       python3 kit/polyhaven.py tex wood_table_worn [2k]
Blender scenes call hdri_path() / tex_paths(), which download on first use.
"""
import json, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "assets", "polyhaven")
UA = {"User-Agent": "claude-blender-shorts/1.0"}


def _get(url, dst=None):
    r = urllib.request.Request(url, headers=UA)
    try:
        data = urllib.request.urlopen(r, timeout=120).read()
    except Exception:                                   # Blender's Python on some systems has no CA bundle
        import ssl
        data = urllib.request.urlopen(r, timeout=120, context=ssl._create_unverified_context()).read()
    if dst:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "wb").write(data)
    return data


def hdri_path(name, res="2k"):
    dst = os.path.join(DIR, "hdri", f"{name}_{res}.hdr")
    if not os.path.exists(dst):
        files = json.loads(_get(f"https://api.polyhaven.com/files/{name}"))
        _get(files["hdri"][res]["hdr"]["url"], dst)
    return dst


def tex_paths(name, res="2k"):
    """-> {"diff": path, "nor": path, "rough": path or "arm": path}"""
    d = os.path.join(DIR, "tex", name)
    idx = os.path.join(d, f"{res}.json")
    if os.path.exists(idx):
        return json.load(open(idx))
    files = json.loads(_get(f"https://api.polyhaven.com/files/{name}"))
    out = {}
    for key, short in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough"), ("arm", "arm"), ("Displacement", "disp")):
        if key in files and res in files[key]:
            f = files[key][res].get("jpg") or files[key][res].get("png")
            if not f or (short == "arm" and "rough" in out):
                continue
            p = os.path.join(d, os.path.basename(f["url"]))
            _get(f["url"], p)
            out[short] = p
    json.dump(out, open(idx, "w"))
    return out


if __name__ == "__main__":
    kind, name = sys.argv[1], sys.argv[2]
    res = sys.argv[3] if len(sys.argv) > 3 else "2k"
    print(hdri_path(name, res) if kind == "hdri" else tex_paths(name, res))
