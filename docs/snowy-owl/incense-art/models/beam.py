"""The great beam between two columns, seen from a little below: painted panels, carved supports, a smaller beam above. beam.py -- OUT HEIGHT SAMPLES"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hall import *
bpy.ops.wm.read_factory_settings(use_empty=True); B = {k: Bag() for k in ("red", "deep", "gold", "teal", "green", "wood")}; F = Frame(-math.pi / 2); L = 3.4
def bar(z, half, dz, deep, bag): n = 90; x = np.linspace(-half, half, n); a = np.linspace(0, TAU, 33)[:-1]; sq = lambda c: np.sign(c) * np.abs(c) ** 0.42; sheet(B[bag], np.stack([np.broadcast_to(x[:, None], (n, 32)), np.broadcast_to(sq(np.cos(a)) * deep, (n, 32)), z + 0.05 * (1 - (x[:, None] / half) ** 2) + np.broadcast_to(sq(np.sin(a)) * dz, (n, 32))], -1), closed=True)
bar(0.30, L, 0.29, 0.20, "red")
bow = lambda x: 0.05 * (1 - (x / L) ** 2)
def panel(x0, x1, lo, hi, bag, kind, repeat=1, edge=True):   # a painted field on the face of the beam, with its pattern in relief
    n, m = max(30, int((x1 - x0) * 170)), 96; x, z = np.meshgrid(np.linspace(x0, x1, n), np.linspace(lo, hi, m), indexing="ij"); u, v = (x - x0) / (x1 - x0), (z - lo) / (hi - lo); y = -0.206; up = bow(x)
    F.box(B[bag], -y - 0.002, (x0 + x1) / 2, (lo + hi) / 2 + bow((x0 + x1) / 2), 0.004, (x1 - x0) / 2, (hi - lo) / 2)
    h = scroll(u * repeat, v) if kind == "cloud" else thunder(u * repeat, v * max(1, round((hi - lo) / (x1 - x0) * repeat))) if kind == "thunder" else 0 * u; h = h * ease(np.minimum(np.minimum(u, 1 - u) * (x1 - x0), np.minimum(v, 1 - v) * (hi - lo)), 0.012, 0.03); sheet(B["gold"], np.stack([x, y - 0.002 + 0.008 - 0.018 * h, z + up], -1))
    if edge:
        for zz in (lo, hi): tube(B["gold"], [(q, y - 0.010, zz + bow(q)) for q in np.linspace(x0, x1, 24)], 0.011, sides=8)
        for q in (x0, x1): tube(B["gold"], [(q, y - 0.010, lo + bow(q)), (q, y - 0.010, hi + bow(q))], 0.011, sides=8)
for s in (-1, 1):
    for a, b, bag, kind, rep in ((0.95, 1.55, "green", "cloud", 1), (1.60, 1.78, "red", "plain", 1), (1.83, 2.75, "teal", "cloud", 2), (2.80, 3.22, "green", "thunder", 2)): panel(min(s * a, s * b), max(s * a, s * b), 0.09, 0.51, bag, kind, rep)
panel(-0.90, 0.90, 0.09, 0.51, "teal", "cloud", 4)
# carved supports, then the second beam and the round purlin it carries
for x in (-2.35, -0.95, 0.95, 2.35):
    n, m = 60, 60; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m), indexing="ij"); half = 0.40 * (1 - 0.62 * v ** 1.4) + 0.03 * np.sin(v * 9); h = scroll(u * 0.5 + 0.5, v * 0.9 + 0.05); P = np.stack([x + u * half, -0.10 - 0.05 * h * (1 - u ** 8), 0.60 + bow(x) + v * 0.36], -1); sheet(B["gold"], P); F.box(B["deep"], 0, x, 0.78 + bow(x), 0.09, 0.17, 0.18, top=0.7)
    F.box(B["green"], 0.02, x, 1.00, 0.13, 0.15, 0.035, top=1.2); F.box(B["gold"], 0.02, x, 1.04, 0.16, 0.18, 0.006)
bar(1.16, 2.95, 0.13, 0.15, "teal"); [tube(B["gold"], [(x, -0.153, 1.16 + z + 0.05 * (1 - (x / 2.95) ** 2)) for x in np.linspace(-2.95, 2.95, 40)], 0.008, sides=6) for z in (-0.085, 0.085)]
bar(1.42, L, 0.10, 0.10, "red")
finish(B, paints(), smooth=("red", "gold", "teal")); snap("beam", (-3.45, 3.45, -0.10, 1.62), pitch=16)
