"""The wind bell under the eave, and the plate that catches the wind. blender -b --factory-startup --python bell.py -- OUT PIXELS SAMPLES"""
import sys, os, math, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; import numpy as np
from kit import *
OUT, PX, SPP = sys.argv[sys.argv.index("--") + 1:][:3]; PX, SPP = int(PX), int(SPP)
def ring(bag, at, r, thick, tall=1.0, turn=0.0, flat=False, n=40):   # a link of the chain, or a band around the bell
    a = np.arange(n + 1) / n * math.tau; p = np.stack([np.cos(a) * r, 0 * a, np.sin(a) * r * tall], -1) if not flat else np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a], -1)
    c, s = math.cos(turn), math.sin(turn); p = np.stack([p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c, p[:, 2]], -1) + np.array(at); tube(bag, p, thick, sides=10, caps=False, up=(0, 1, 0.01) if not flat else (0, 0, 1))
def scene(part):
    bpy.ops.wm.read_factory_settings(use_empty=True); bronze, gold, dark = Bag(), Bag(), Bag()
    if part == "bell":
        ring(gold, (0, 0, -0.045), 0.036, 0.010, 1.25); ring(gold, (0, 0, -0.130), 0.034, 0.010, 1.45, math.pi / 2); ring(gold, (0, 0, -0.215), 0.034, 0.010, 1.25)
        ring(bronze, (0, 0, -0.275), 0.050, 0.017, 0.95)
        prof = [(0.020, -0.300), (0.090, -0.305), (0.142, -0.322), (0.168, -0.350), (0.176, -0.385), (0.181, -0.45), (0.187, -0.52), (0.196, -0.59), (0.212, -0.655), (0.238, -0.71), (0.266, -0.752), (0.283, -0.782), (0.272, -0.786), (0.246, -0.752), (0.218, -0.70), (0.190, -0.63), (0.17, -0.5)]
        m = 96; a = np.arange(m) / m * math.tau; v = []
        for i, (r, z) in enumerate(prof): k = max(0, (-z - 0.60) / 0.186) ** 2.2; lobe = np.cos(a * 8); v.append(np.stack([np.cos(a) * r * (1 + 0.022 * lobe * k), np.sin(a) * r * (1 + 0.022 * lobe * k), z - 0.017 * lobe * k + 0 * a], -1))
        v = np.concatenate(v); q = lambda i0, i1: [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(i0, i1) for j in range(m)]; bronze.add(v, q(0, 11)); dark.add(v, q(11, len(prof) - 1))
        for z, r, t in ((-0.352, 0.171, 0.009), (-0.372, 0.176, 0.006), (-0.470, 0.186, 0.006), (-0.560, 0.194, 0.009), (-0.582, 0.198, 0.006)): ring(gold, (0, 0, z), r, t, flat=True, n=72)
        for j in range(8):   # panels with small studs
            b = (j + 0.5) / 8 * math.tau; tube(gold, [(math.cos(b) * r, math.sin(b) * r, z) for r, z in ((0.178, -0.378), (0.184, -0.46), (0.194, -0.555))], 0.006, sides=6)
            for z, r in ((-0.400, 0.180), (-0.436, 0.183)):
                for o in (-0.22, 0, 0.22): c = j / 8 * math.tau + o; lathe(bronze, [(0.012, 0), (0.010, 0.006), (0.004, 0.010)], at=(0, 0, 0), sides=8) if False else tube(gold, [(math.cos(c) * r, math.sin(c) * r, z), (math.cos(c) * (r + 0.013), math.sin(c) * (r + 0.013), z)], [0.012, 0.005], sides=8)
    else:   # the rod, a small weight and a plate cut like a cloud
        tube(dark, [(0, 0, 0), (0, 0, -0.44)], 0.008, sides=8); lathe(gold, [(0.010, -0.36), (0.030, -0.375), (0.036, -0.400), (0.028, -0.425), (0.008, -0.44)], sides=16); ring(gold, (0, 0, -0.462), 0.018, 0.006, 1.2)
        half = [(0.000, 0.000), (0.026, -0.008), (0.036, -0.045), (0.070, -0.066), (0.118, -0.060), (0.156, -0.090), (0.164, -0.140), (0.136, -0.178), (0.098, -0.176), (0.082, -0.150), (0.100, -0.128), (0.074, -0.124), (0.062, -0.160), (0.082, -0.205), (0.076, -0.262), (0.046, -0.305), (0.000, -0.350)]
        def cut(k, y, bag, t):
            f = np.array(half, float); p = [f[0]]
            for i in range(len(f) - 1): a, b, c, d = f[max(0, i - 1)], f[i], f[i + 1], f[min(len(f) - 1, i + 2)]; p += [0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) for u in np.linspace(0, 1, 6)[1:]]
            p = np.array(p); mid = np.array([0, -0.165]); full = np.concatenate([p, p[-2:0:-1] * np.array([-1, 1])]); full = mid + (full - mid) * k; n = len(full); z0 = -0.482
            v = [(x, y - t, z + z0) for x, z in full] + [(x, y + t, z + z0) for x, z in full]; bag.add(v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
        cut(1.0, 0, bronze, 0.009); cut(0.70, -0.006, gold, 0.006); cut(0.55, -0.011, bronze, 0.004)
    M = dict(bronze=pigment("bronze", (104, 126, 112)), gold=pigment("gold", (198, 156, 88)), dark=pigment("dark", (58, 54, 52)))
    for n, b in dict(bronze=bronze, gold=gold, dark=dark).items(): b.make(n, M[n], smooth=part == "bell" or n == "dark")
    moon = sun((-0.72, 0.42, -0.55), (1, 1, 1), 3.2, 3, "moon"); lampl = sun((0.86, 0.38, 0.22), (1, 0.62, 0.28), 2.6, 25, "lamp"); w = sky((1, 1, 1), 1.0); bg = w.node_tree.nodes["Background"]
    def only(m, l, a):
        def go(): moon.hide_render, lampl.hide_render = not m, not l; bg.inputs["Strength"].default_value = a
        return go
    box = (-0.34, 0.34, -0.86, 0.02) if part == "bell" else (-0.20, 0.20, -0.86, 0.02); H = PX; W = int(PX * (box[1] - box[0]) / (box[3] - box[2])); setup(W, H, SPP); cz = (box[2] + box[3]) / 2; camera((0, -9, cz - 1.75), (0, 0, cz), ortho=max(box[1] - box[0], box[3] - box[2]))
    shoot(OUT, part, {"moon": only(1, 0, 0), "sky": only(0, 0, 1.0), "lamp": only(0, 1, 0)}); json.dump(dict(box=box), open(os.path.join(OUT, part + ".json"), "w"))
scene("bell"); scene("plate")
