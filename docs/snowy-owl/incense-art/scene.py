"""Paints every picture of the incense film: transparent WebP files, saved in art/ (small, for phones) and art/large/.

Run it with:
    blender --background --python scene.py
Only some of them, for example:
    blender --background --python scene.py -- burner student
Needs Blender 5 and nothing else.

How it works. Each file in models/ builds one thing in three dimensions and photographs it once for every light: the
sun, the open sky, the lamps, its own flame. A painter (models/paint_hall.py) then reads those photographs, together
with the depth, the slopes and the edges of every piece, and paints from them: flat washes in two or three tones, and
ink lines where forms meet. Each thing is painted twice, by candlelight ("dim") and in the first sun ("day"); the film
lets the shafts of light decide where the second one shows. So what you see is brushwork, not renders.
"""
import json, os, shutil, subprocess, sys, tempfile, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "models"))
from ink import save, shrink, step              # noqa: E402
from paint_hall import HOW, paint_hall          # noqa: E402

# ---- settings ----------------------------------------------------------------
QUALITY = 74   # WebP quality of the large pictures
# what is built: pixels high, samples of light; then, for phones, part of its width and WebP quality.
# Keep the phones' set under 160 KB in total.
THINGS = {
    "column": (2100, 20, .25, 58), "beam": (620, 20, .24, 58), "back": (900, 24, .27, 58), "burner": (1100, 32, .36, 62),
    "candles": (1100, 48, .22, 58), "student": (1100, 28, .36, 62), "lantern": (900, 32, .20, 58), "ember": (700, 40, .40, 70),
}
ART = os.path.join(HERE, "art")
# ------------------------------------------------------------------------------


def build(name, work):
    pixels, samples = THINGS[name][:2]
    run = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(HERE, "models", name + ".py"), "--", work, str(pixels), str(samples)], capture_output=True, text=True, errors="replace")
    if run.returncode:
        raise SystemExit("%s.py did not work:\n%s" % (name, (run.stdout + run.stderr)[-3000:]))


def paint(name, work):
    """From the photographs in the work folder to the finished pictures."""
    o, (_, _, small, quality) = paint_hall(name, folder=work, **HOW[name]), THINGS[name]
    if name == "ember":   # its stick fades into the line that the film draws
        w = o["a"].shape[1]
        o["a"] = o["a"] * (1 - step((np.arange(w) + 0.5)[None] / w, 0.34, 0.58))
    for light in ("dim", "day"):
        save(os.path.join(ART, "large", "%s_%s.webp" % (name, light)), o[light], o["a"], QUALITY)
        c, clear = shrink(o[light], o["a"], small)
        save(os.path.join(ART, "%s_%s.webp" % (name, light)), c, clear, quality)


def main():
    if bpy.app.version < (5, 0, 0):
        raise SystemExit("This needs Blender 5 or newer. You have " + bpy.app.version_string)
    asked = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    unknown = [n for n in asked if n not in THINGS]
    if unknown:
        raise SystemExit("There is no picture called %s. There are: %s" % (", ".join(unknown), ", ".join(THINGS)))
    names = asked or list(THINGS)
    os.makedirs(os.path.join(ART, "large"), exist_ok=True)
    work, t0, notes = tempfile.mkdtemp(prefix="polaris-"), time.time(), {}
    try:
        for k, name in enumerate(names):
            t = time.time()
            build(name, work)
            paint(name, work)
            notes[name] = json.load(open(os.path.join(work, name + ".json")))
            print("%d of %d: %s, %.0f seconds" % (k + 1, len(names), name, time.time() - t), flush=True)
    finally:
        shutil.rmtree(work, ignore_errors=True)
        shutil.rmtree(os.path.join(HERE, "models", "__pycache__"), ignore_errors=True)   # Python's own leftovers
    size = lambda d: sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d) if f.endswith(".webp")) / 1024
    print("\nPainted in %.1f minutes. Small pictures: %.0f KB. Large ones: %.0f KB." % ((time.time() - t0) / 60, size(ART), size(os.path.join(ART, "large"))))
    print("For WC_BOX and WC_TIPS in index.html, if a model has changed (left, right, low, high, in metres; then the tips of wicks and sticks):")
    for n, b in notes.items():
        print("  %s: %s%s" % (n, b["box"], "  tips: %s" % b["tips"] if "tips" in b else ""))


main()
