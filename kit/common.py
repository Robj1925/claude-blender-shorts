import os, shutil, sys, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def find_blender():
    """Path of the Blender program, or None."""
    env = os.environ.get("BLENDER")
    cands = [env, shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender",
             os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender")]
    cands += sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe"), reverse=True)
    cands += sorted(glob.glob("/usr/bin/blender*") + glob.glob("/snap/bin/blender") + glob.glob("/opt/blender*/blender"))
    for c in cands:
        if c and os.path.exists(c):
            return c
    return None


def venv_python():
    p = os.path.join(ROOT, ".venv", "Scripts" if os.name == "nt" else "bin", "python.exe" if os.name == "nt" else "python")
    return p if os.path.exists(p) else sys.executable
