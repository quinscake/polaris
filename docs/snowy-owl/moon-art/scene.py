"""Paints every picture of the cloud film: transparent WebP files, saved in art/ (small, for phones) and art/large/.

Run it with:
    blender --background --python scene.py
Only some of them, for example:
    blender --background --python scene.py -- moon bell
Needs Blender 5 and nothing else.

How it works. Each file in models/ builds one thing in three dimensions and photographs it once for every light: the
moon, the sky, the lamps. A painter then reads those photographs, together with the depth, the slopes and the edges of
every piece, and paints from them: flat washes in two or three tones, and ink lines where forms meet. So what the film
shows is brushwork, not renders.
"""
import json, os, shutil, subprocess, sys, tempfile, time
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "models"))
from ink import save, shrink                    # noqa: E402
from paint_cloud import paint_cloud             # noqa: E402
from paint_land import paint_land               # noqa: E402
from paint_mist import paint_mist               # noqa: E402
from paint_moon import paint_moon               # noqa: E402

# ---- settings ----------------------------------------------------------------
QUALITY = 70   # WebP quality of the large pictures
# How each picture is saved: part of its painted width for large screens; then part of its width and WebP quality for phones.
# Keep the phones' set under 160 KB in total. The eave fills the screen when the film opens, so it stays sharp. Clouds are
# soft and can be small, but they need a high quality: in pale tones a low one leaves pink and green patches.
SIZES = {
    "eave_night": (1, .36, 55), "hall_lit": (1, .27, 60), "hall_lamp": (.5, .16, 45),
    "left_lit": (1, .19, 60), "right_lit": (1, .18, 60), "pine_lit": (1, .20, 62), "moon": (1, .30, 55),
    "tower_free": (1, .24, 80), "bank_free": (1, .25, 80), "low_free": (1, .19, 80),       # the moon beside them
    "tower_edge": (.6, .36, 86), "bank_edge": (.6, .37, 86), "low_edge": (.6, .32, 86),    # the moon behind them: only its light, the rest is clear
    "bell_night": (1, .30, 60), "plate_night": (1, .30, 60), "bell_lit": (1, .16, 50), "plate_lit": (1, .16, 50),
    "mist_0": (1, .16, 60), "mist_1": (1, .16, 60), "mist_2": (1, .16, 60),
}
ART = os.path.join(HERE, "art")
# what is built: the model, its pixels (height; width for pine and clouds), how many samples of light, and more words for it
MODELS = {
    "hall": ("pavilion.py", 1700, 20), "eave": ("pavilion.py", 1600, 24, "close"), "left": ("peaks.py", 1000, 20), "right": ("peaks.py", 1050, 20), "pine": ("pine.py", 1000, 20),
    "tower": ("cloud.py", 1200, 14), "bank": ("cloud.py", 1200, 14), "low": ("cloud.py", 1400, 14), "bell": ("bell.py", 520, 32),
}
# ------------------------------------------------------------------------------


def build(name, work):
    model, pixels, samples, *more = MODELS[name]
    words = [work] + ([name] if model in ("peaks.py", "cloud.py") else []) + [str(pixels), str(samples)] + more
    run = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(HERE, "models", model), "--"] + words, capture_output=True, text=True, errors="replace")
    if run.returncode:
        raise SystemExit("%s did not work:\n%s" % (model, (run.stdout + run.stderr)[-3000:]))


def keep(name, rgb, a, steps=0):
    """Saves one picture twice: for large screens and for phones. steps: how many steps from clear to solid are enough (fewer weigh less)."""
    large, small, quality = SIZES[name]
    for folder, part, q in ((os.path.join(ART, "large"), large, QUALITY), (ART, small, quality)):
        c, clear = shrink(rgb, a, part) if part < 1 else (rgb, a)
        save(os.path.join(folder, name + ".webp"), c, (clear * steps).round() / steps if steps else clear, q)


def paint(name, work):
    """From the photographs in the work folder to the finished pictures."""
    if name == "moon":
        return keep("moon", *paint_moon(900))
    if name == "mist":
        for i in range(3):
            keep("mist_%d" % i, *paint_mist(i))
        return
    if name in ("tower", "bank", "low"):
        o = paint_cloud(name, folder=work)
        keep(name + "_edge", o["edge"], o["edge_a"], 16)     # the moon behind it
        keep(name + "_free", o["free"], o["a"])     # the moon beside it
        return
    if name in ("bell", "plate"):
        o = paint_land(name, lamp=1, metal=1, tall=900, folder=work)
        keep(name + "_night", o["night"], o["a"])
        keep(name + "_lit", o["lit"], o["a"])
        return
    how = {"hall": dict(lamp=1, foot=(0.0, 0.14), sides=(0.36, 0.22)), "eave": dict(lamp=1, rim=0.10), "pine": dict(foot=(0.0, 0.18))}.get(name, dict(foot=(0.0, 0.20)))
    o = paint_land(name, folder=work, **how)
    if name == "eave":
        return keep("eave_night", o["night"], o["a"])
    keep(name + "_lit", o["lit"], o["a"])
    if name == "hall":
        keep("hall_lamp", o["lamp"], o["lamp_a"])


def main():
    if bpy.app.version < (5, 0, 0):
        raise SystemExit("This needs Blender 5 or newer. You have " + bpy.app.version_string)
    asked = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    everything = list(MODELS) + ["moon", "mist"]
    unknown = [n for n in asked if n not in everything]
    if unknown:
        raise SystemExit("There is no picture called %s. There are: %s" % (", ".join(unknown), ", ".join(everything)))
    names = asked or everything
    os.makedirs(os.path.join(ART, "large"), exist_ok=True)
    work, t0, boxes = tempfile.mkdtemp(prefix="polaris-"), time.time(), {}
    try:
        for k, name in enumerate(names):
            t = time.time()
            if name in MODELS:
                build(name, work)
            for part in (("bell", "plate") if name == "bell" else (name,)):
                paint(part, work)
                if os.path.exists(os.path.join(work, part + ".json")):
                    boxes[part] = json.load(open(os.path.join(work, part + ".json")))
            print("%d of %d: %s, %.0f seconds" % (k + 1, len(names), name, time.time() - t), flush=True)
    finally:
        shutil.rmtree(work, ignore_errors=True)
        shutil.rmtree(os.path.join(HERE, "models", "__pycache__"), ignore_errors=True)   # Python's own leftovers
    size = lambda d: sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d) if f.endswith(".webp")) / 1024
    print("\nPainted in %.1f minutes. Small pictures: %.0f KB. Large ones: %.0f KB." % ((time.time() - t0) / 60, size(ART), size(os.path.join(ART, "large"))))
    if boxes:
        print("The part of the world each picture shows (left, right, low, high), for MN_AT in index.html if a model's frame has changed:")
        for n, b in boxes.items():
            print("  %s: %s" % (n, [round(v, 3) for v in b["box"]]))


main()
