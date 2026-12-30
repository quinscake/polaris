"""The old pine on its ledge. blender -b --factory-startup --python pine.py -- OUT PIXELS SAMPLES"""
import sys, os, math, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; import numpy as np
from kit import *; from rock import *; from plants import Plants
OUT, PX, SPP = sys.argv[sys.argv.index("--") + 1:][:3]; PX, SPP = int(PX), int(SPP); bpy.ops.wm.read_factory_settings(use_empty=True); rng = np.random.default_rng(6)
rock = pigment("rock", (108, 134, 140)); P_ = Plants(9); bark = Bag(); needle = [Bag(), Bag(), Bag()]
TOPS = []
for x, y, r, h, seed, flat, sq in ((0.07, 0.06, 0.50, 0.60, 61, True, 0.46), (-0.30, -0.02, 0.115, 0.52, 62, True, 0.8), (-0.165, -0.115, 0.085, 0.44, 63, False, 0.8), (-0.035, -0.150, 0.105, 0.47, 66, False, 0.7), (0.090, -0.150, 0.100, 0.40, 64, False, 0.7), (0.195, -0.130, 0.110, 0.47, 67, False, 0.8), (-0.425, 0.04, 0.050, 0.44, 65, False, 1.0)):
    P, crack = column(x, y, r, h, seed, foot=-h - {61: 0, 62: 0.006, 63: 0.012, 66: 0.030, 64: 0.085, 67: 0.022, 65: 0.045}[seed], top=1.0 if flat else 0.72, flat=flat, squash=sq, rough=1.0 if seed == 61 else 0.85, **(dict(grain=0.26, na=900) if seed == 61 else {})); skin("ledge%d" % seed, P, rock, crack, hue=BLUE if seed in (64, 66) else GREEN)
    if flat: TOPS.append(P[int(len(P) * 0.985)])
    if not flat:
        for q in ledge_spots(P, 20, seed, 0.45, 0.4): P_.bush(q, rng.uniform(0.005, 0.013))
def grass(at, s):   # a tuft
    for j in range(9): d = (j - 4) / 4 + rng.uniform(-0.2, 0.2); k = np.linspace(0, 1, 5)[:, None]; p = at + np.array([rng.uniform(-0.002, 0.002), 0, 0]) + k * np.array([d * s * 0.55, 0, s]) + k * k * np.array([d * s * 0.35, 0, -s * 0.35]); tube(needle[j % 2], p, np.linspace(0.0011, 0.0002, 5), sides=4, caps=False)
def ground(edge=0.0):   # a point on the level top, or near its front edge
    rim = TOPS[0] if rng.random() < 0.8 else TOPS[1]; k = rng.integers(0, len(rim)); c = rim.mean(0); f = rng.uniform(0.86, 0.97) if edge else math.sqrt(rng.random()) * 0.94; return c + (rim[k] - c) * f
n = 0
while n < 150:
    q = ground(n % 3 == 0)
    if q[1] < 0.06 and -0.47 < q[0] < 0.24: grass(q - np.array([0, 0, 0.002]), rng.uniform(0.008, 0.021)); n += 1
n = 0
while n < 44:
    q = ground(True)
    if q[1] < 0.0 and -0.47 < q[0] < 0.24: P_.bush(q - np.array([0, 0, 0.004]), rng.uniform(0.004, 0.010)); n += 1
P_.make()
# bark: a crooked limb with plates of bark, by displacement
def curve3(q, n):
    q = np.array(q, float); out = []
    for i in range(len(q) - 1): a, b, c, d = q[max(0, i - 1)], q[i], q[i + 1], q[min(len(q) - 1, i + 2)]; out += [0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) for u in np.linspace(0, 1, n, endpoint=False)]
    return np.array(out + [q[-1]])
def limb(q, r0, r1, seed, sides=26, n=26):
    p = curve3([(a, b, c) for a, b, c in q], n); m = len(p); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(t, (0, 1, 0)); u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.cross(u, t); a = np.arange(sides) / sides * math.tau; k = np.linspace(0, 1, m); r = r0 + (r1 - r0) * k ** 0.8
    dirs = u[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None]; s = np.cumsum(np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=1)]); at = np.stack([np.cos(a)[None] * 1.5 + 0 * s[:, None], np.sin(a)[None] * 1.5 + 0 * s[:, None], (s[:, None] + 0 * a[None]) / r0 * 0.75], -1) + seed * 7.7
    e, c = cells(at * np.array([0.95, 0.95, 0.62]), seed); bump = 0.20 * smooth(e, 0.0, 0.22) + 0.14 * (c - 0.5) + 0.22 * noise3(at * 0.35, seed + 3); v = p[:, None] + dirs * (r[:, None] * (0.86 + bump))[..., None]; skin("limb%d" % seed, v, M_bark, 0.55 * (1 - smooth(e, 0.02, 0.10)))
M_bark = pigment("bark", (112, 88, 78))
def pad(c, w, seed, flat=0.34):   # a cloud of needles: fans standing on a low dome
    R = np.random.default_rng(seed); n = int(1500 * w); c = np.array(c, float); P2.clump(c + np.array([0, 0.004, -0.004]), w * 0.80, 0.26, seed)
    for _ in range(n):
        a, b = R.uniform(0, math.tau), math.sqrt(R.random()); h = math.sqrt(max(0, 1 - b * b)); o = c + np.array([math.cos(a) * b * w, math.sin(a) * b * w * 0.7, h * w * flat - 0.002]); l = R.uniform(0.0085, 0.0145); up = np.array([math.cos(a) * b * 0.9, math.sin(a) * b * 0.6 - 0.25, 0.75]); tone = min(2, int((h * 0.9 + R.uniform(-0.25, 0.35)) * 3)) if h > 0 else 0
        for _k in range(13): d = up + R.normal(0, 0.62, 3) * np.array([1, 0.7, 0.55]); d /= np.linalg.norm(d); tip = o + d * l; sdv = np.cross(d, (0, 1, 0)); sdv = sdv / (np.linalg.norm(sdv) + 1e-9) * 0.00062; needle[max(0, tone)].add([o - sdv, o + sdv, tip + sdv * 0.25, tip - sdv * 0.25], [(0, 1, 2, 3)], piece=seed * 100 + tone)
P2 = Plants(12)
for i, (dx, dy, r) in enumerate(((-0.105, -0.045, 0.0125), (0.082, -0.050, 0.0115), (-0.030, -0.085, 0.0110), (0.110, 0.015, 0.0100), (-0.075, 0.020, 0.0095), (0.035, -0.095, 0.0080))):   # roots, holding on to the rock
    limb([(0.018 + dx * 0.04, dy * 0.05, 0.030), (0.016 + dx * 0.28, dy * 0.28, 0.010), (0.014 + dx * 0.62, dy * 0.66, 0.004), (0.012 + dx, dy, -0.006)], r, r * 0.30, 30 + i, sides=18, n=16)
limb([(0.022, 0, -0.03), (0.000, 0, 0.045), (0.014, 0, 0.105), (-0.010, 0, 0.165), (-0.054, 0, 0.212), (-0.084, 0, 0.258), (-0.070, 0, 0.310), (-0.052, 0, 0.342)], 0.0215, 0.0065, 1)
for q, r, s in (([(0.012, -0.01, 0.085), (-0.050, -0.03, 0.118), (-0.120, -0.045, 0.106), (-0.190, -0.05, 0.126), (-0.262, -0.05, 0.112), (-0.318, -0.05, 0.124)], 0.0125, 2), ([(-0.022, 0, 0.180), (-0.090, 0.01, 0.206), (-0.150, 0.02, 0.196), (-0.212, 0.02, 0.216)], 0.0095, 3), ([(0.006, 0, 0.135), (0.050, 0.01, 0.178), (0.090, 0.01, 0.186), (0.128, 0.01, 0.206)], 0.0090, 4), ([(-0.080, 0, 0.252), (-0.120, 0, 0.286), (-0.166, 0.01, 0.284)], 0.0066, 5), ([(-0.066, 0, 0.312), (-0.020, 0, 0.326), (0.022, 0, 0.322)], 0.0060, 6), ([(-0.120, -0.045, 0.106), (-0.150, -0.055, 0.088), (-0.186, -0.06, 0.084)], 0.0050, 7), ([(0.050, 0.01, 0.178), (0.072, -0.01, 0.150), (0.106, -0.02, 0.146)], 0.0048, 8)): limb(q, r, r * 0.38, s)
for i, (x, y, z, w) in enumerate([(-0.105, -0.05, 0.121, 0.040), (-0.170, -0.05, 0.136, 0.046), (-0.238, -0.05, 0.130, 0.050), (-0.306, -0.05, 0.133, 0.044), (-0.180, -0.065, 0.092, 0.034), (-0.108, 0.01, 0.216, 0.040), (-0.165, 0.02, 0.210, 0.046), (-0.216, 0.02, 0.226, 0.040), (0.060, 0.01, 0.192, 0.038), (0.112, 0.01, 0.206, 0.050), (0.150, 0.01, 0.222, 0.036), (0.106, -0.02, 0.155, 0.036), (-0.124, 0.0, 0.298, 0.040), (-0.170, 0.01, 0.294, 0.036), (-0.020, 0.0, 0.336, 0.042), (0.030, 0.0, 0.332, 0.038), (-0.058, 0.0, 0.352, 0.052), (-0.098, 0.0, 0.336, 0.034)]): pad((x, y, z), w, 20 + i)
P2.leaf.make("under", pigment("under", (30, 58, 54)), True); P2.leaf2.make("under2", pigment("under2", (34, 64, 58)), True)
for b, n, c in zip(needle, ("n0", "n1", "n2"), ((46, 82, 72), (74, 116, 90), (118, 152, 108))): b.make(n, pigment(n, c, through=0.35))
moon = sun((-0.42, 0.52, -0.74), (1, 1, 1), 3.2, 3, "moon"); w = sky((1, 1, 1), 1.0); bg = w.node_tree.nodes["Background"]
def only(m, a):
    def go(): moon.hide_render = not m; bg.inputs["Strength"].default_value = a
    return go
box = (-0.50, 0.22, -0.25, 0.41); W, H = PX, int(PX * (box[3] - box[2]) / (box[1] - box[0])); setup(W, H, SPP); cx, cz = (box[0] + box[1]) / 2, (box[2] + box[3]) / 2; camera((cx, -9, cz + 0.95), (cx, 0, cz), ortho=max(box[1] - box[0], box[3] - box[2])); shoot(OUT, "pine", {"moon": only(1, 0), "sky": only(0, 1.0)}); json.dump(dict(box=box), open(os.path.join(OUT, "pine.json"), "w")); print("FACES", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
