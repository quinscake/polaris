"""What the models of the hall share: relief pressed into bronze, stone and wood, the lights of the hall, and its camera."""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from kit import *

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, PX, SPP = os.path.abspath(ARGS[0]), int(ARGS[1]), int(ARGS[2])
RED, DEEP, GOLD, TEAL, GREEN, WOOD, STONE = (128, 44, 36), (82, 32, 28), (208, 162, 88), (44, 100, 106), (74, 124, 98), (92, 58, 42), (150, 138, 120)


def sheet(bag, P, closed=False, piece=None):
    """A surface from a grid of points P[i, j]. closed: the second direction runs round."""
    n, m = P.shape[:2]
    bag.add(P.reshape(-1, 3), [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m if closed else m - 1)], piece)


def turned(profile, rows, cols):
    """A finely divided turned shape, ready for relief: radius and height at every row, angles at every column."""
    p = np.array(profile, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); t = np.linspace(0, s[-1], rows)
    return np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1]), np.arange(cols) / cols * TAU


def ease(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def thunder(u, v):
    """The thunder pattern (leiwen) of old bronzes: square spirals side by side. u, v count them. Gives 0 to 1, the height of the relief."""
    k = np.floor(u).astype(int); x, y = (u % 1) * 2 - 1, (v % 1) * 2 - 1; x = np.where(k % 2, -x, x)
    r = np.maximum(np.abs(x), np.abs(y)); a = np.where(np.abs(x) >= np.abs(y), np.where(x > 0, 0 + (y / np.maximum(r, 1e-6)) / 8, 0.5 - (y / np.maximum(r, 1e-6)) / 8), np.where(y > 0, 0.25 - (x / np.maximum(r, 1e-6)) / 8, 0.75 + (x / np.maximum(r, 1e-6)) / 8)) % 1
    turn = (r * 3.1 - a) % 1; return ease(np.abs(turn - 0.5), 0.17, 0.27) * ease(1 - r, 0.03, 0.12)


def scroll(u, v, seed=0):
    """Curling clouds in low relief: lines of equal height around a few centres."""
    x, y = (u % 1) * 2 - 1, v * 2 - 1; h = np.zeros(np.broadcast(x, y).shape)
    for cx, cy, r, s in ((-0.55, -0.15, 0.42, 1), (0.02, 0.22, 0.50, -1), (0.58, -0.12, 0.42, 1), (-0.15, -0.62, 0.30, -1), (0.35, 0.68, 0.26, 1)):
        d = np.hypot(x - cx, (y - cy) * 0.8); a = np.arctan2(y - cy, x - cx) / TAU * s; w = ease(r - d, 0, 0.05); h = np.maximum(h, w * (0.45 + 0.55 * ease(np.abs(((d / r * 2.2 - a) % 1) - 0.5), 0.12, 0.30)))
    return h


def paints(**more):
    """The pigments of the hall."""
    c = dict(red=RED, deep=DEEP, gold=GOLD, teal=TEAL, green=GREEN, wood=WOOD, stone=STONE); c.update(more)
    return {k: v if not isinstance(v, tuple) else pigment(k, v) for k, v in c.items()}


def finish(bags, colors, smooth=()):
    for n, b in bags.items():
        b.make(n, colors[n], smooth=n in smooth)


def snap(name, box, pitch=0.0, turn=0.0, far=60.0, lens=None, lamp_from=((0.75, -0.55, -0.30), 30), sun_from=(-0.55, 0.42, -0.72), extra=None, note=None):
    """Photographs the model in the lights of the hall. box: left, right, low, high, in metres on the picture. pitch: how far the camera looks up, in degrees."""
    p = math.radians(pitch); w, h = box[1] - box[0], box[3] - box[2]; H = PX; W = max(2, int(PX * w / h)); setup(W, H, SPP)
    mid = np.array([(box[0] + box[1]) / 2, 0, 0]) + np.array([0, -math.sin(p), math.cos(p)]) * ((box[2] + box[3]) / 2); eye = mid + np.array([0, -math.cos(p), -math.sin(p)]) * far
    c = camera(eye, mid, ortho=max(w, h)); c.data.sensor_fit = "AUTO"
    s = sun(sun_from, (1, 1, 1), 3.2, 2.0, "sun"); l = sun(lamp_from[0], (1, 0.62, 0.28), 2.6, lamp_from[1], "lamp"); bg = sky((1, 1, 1), 1.0).node_tree.nodes["Background"]; more = extra or {}

    def only(which):
        def go():
            s.hide_render, l.hide_render = which != "sun", which != "lamp"; bg.inputs["Strength"].default_value = 1.0 if which == "sky" else 0.0
            for k, f in more.items(): f(which == k)
        return go
    shoot(OUT, name, {k: only(k) for k in ["sun", "sky", "lamp"] + list(more)})
    json.dump(dict(box=box, size=[W, H], **(note or {})), open(os.path.join(OUT, name + ".json"), "w")); print("FACES", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), flush=True)
