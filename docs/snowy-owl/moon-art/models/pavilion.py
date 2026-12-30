"""The pavilion, built piece by piece. blender -b --factory-startup --python pavilion.py -- OUT HEIGHT SAMPLES [close]"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from kit import *
from rock import column, skin, ledge_spots, BLUE, GREEN
from plants import Plants

OUT, PX, SPP = sys.argv[sys.argv.index("--") + 1], int(sys.argv[sys.argv.index("--") + 2]), int(sys.argv[sys.argv.index("--") + 3])
CLOSE = "close" in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)

HEX, C30, T30 = math.pi / 3, math.cos(math.pi / 6), math.tan(math.pi / 6)
TURN = -math.pi / 2 + math.radians(13)   # one side looks almost at us, the next one catches the moon
STOREYS = [dict(z=0.46, r=1.04, h=0.90, r0=0.84, r1=1.84, rh=0.46, lift=0.36), dict(z=1.98, r=0.84, h=0.78, r0=0.64, r1=1.56, rh=0.42, lift=0.34), dict(z=3.30, r=0.66, h=0.70, r0=0.02, r1=1.34, rh=1.08, lift=0.34)]
EXT = 0.14

red, dark_red, tile, tile_top, ridge, beam, gold, stone, paper, wood, bronze = (Bag() for _ in range(11))


def roof(s, F, q, t, up=0.0):
    """A point on one roof side. q: 0 at the top, 1 at the edge. t: -1 to 1 along it. up: lifted off the surface."""
    c = np.abs(t)
    d = C30 * (s["r0"] + (s["r1"] - s["r0"]) * q)
    e = EXT * c ** 5 * q ** 3
    o, l = d * (1 + e), t * d * T30 * (1 + e)
    z = s["z"] + s["h"] + s["rh"] * np.clip(1 - q, 0, 1) ** 1.8 + s["lift"] * c ** 3.4 * q ** 3 + up
    return F.out * np.asarray(o)[..., None] + F.along * np.asarray(l)[..., None] + np.stack([0 * z, 0 * z, z], -1)


tips = []
for n, s in enumerate(STOREYS):
    r, z, h = s["r"], s["z"], s["h"]
    wall = r * C30
    half = r * C30 * T30
    for k in range(6):
        F = Frame(TURN + k * HEX)
        # --- roof: pan tiles in courses, then the round cover tiles over them
        Q, S = 40, 34
        q, t = np.meshgrid(np.linspace(0, 1, Q), np.linspace(-1, 1, S), indexing="ij")
        step = ((q * 13) % 1) * 0.010
        v = roof(s, F, q, t, step).reshape(-1, 3)
        tile.add(v, [(i * S + j, i * S + j + 1, (i + 1) * S + j + 1, (i + 1) * S + j) for i in range(Q - 1) for j in range(S - 1)])
        L = C30 * s["r1"] * T30
        rows = int(L * 2 / 0.092)
        for j in range(rows):
            u = (j + 0.5) / rows * 2 * L - L
            d0 = max(abs(u) / T30 * 1.015, C30 * s["r0"] + 0.01)
            q0 = (d0 / C30 - s["r0"]) / (s["r1"] - s["r0"])
            if q0 > 0.97:
                continue
            m = 6 + int((1 - q0) * 34)
            qs = np.linspace(q0, 1.0, m)
            d = C30 * (s["r0"] + (s["r1"] - s["r0"]) * qs)
            ts = np.clip(u / (d * T30), -1, 1)
            p = roof(s, F, qs, ts, 0.006)
            rr = 0.026 * (1 + 0.16 * ((qs * 13) % 1))
            tube(tile_top, p, rr, sides=8, caps=True)
            e = p[-1]   # its round end, a little proud of the edge
            tube(ridge, [e, e + F.out * 0.012], 0.029, sides=10)
        # --- the edge board and the soffit with its rafters
        ts = np.linspace(-1, 1, 41)
        edge = roof(s, F, np.ones(41), ts, -0.030)
        inner = np.stack([F.at(wall + 0.01, a * half, z + h + 0.17) for a in ts])
        low = edge + np.array([0, 0, -0.022])
        dark_red.add(np.concatenate([low, inner]), [(j, j + 1, 41 + j + 1, 41 + j) for j in range(40)])
        red.add(np.concatenate([edge + F.out * 0.004, low + F.out * 0.004]), [(j, j + 1, 41 + j + 1, 41 + j) for j in range(40)])
        m = int(2 * L / 0.075)
        for j in range(m + 1):
            a = j / m * 2 - 1
            e = roof(s, F, np.array(1.0), np.array(a), -0.068)
            i = F.at(wall, a * half, z + h + 0.145)
            tube(wood, [i, i + (e - i) * 0.985], 0.0135, sides=6)
        # --- walls: columns, beams, lattice doors with paper
        top = z + h * 0.80
        for a in (-1 / 3, 1 / 3):
            c = F.at(wall, a * half, 0)
            tube(red, [c + [0, 0, z], c + [0, 0, top]], 0.026, sides=12)
        c = F.at(wall, half, 0)
        tube(red, [c + [0, 0, z], c + [0, 0, top + 0.10]], 0.036, sides=14)
        lathe(stone, [(0.058, 0), (0.060, 0.02), (0.045, 0.045)], at=(c[0], c[1], z), sides=14)
        F.box(beam, wall, 0, top + 0.036, 0.026, half * 1.02, 0.036)
        F.box(gold, wall + 0.027, 0, top + 0.036, 0.002, half * 0.30, 0.016)
        for a in (-0.72, 0.72):
            F.box(gold, wall + 0.027, a * half, top + 0.036, 0.002, half * 0.10, 0.012)
        F.box(red, wall, 0, top + 0.088, 0.034, half * 1.04, 0.013)
        F.box(red, wall, 0, z + h * 0.70, 0.018, half, 0.012)   # above the doors a band of small lattice
        F.box(paper, wall - 0.012, 0, z + h * 0.755, 0.003, half * 0.98, h * 0.045)
        for j in range(25):
            F.box(red, wall, (j / 24 * 2 - 1) * half * 0.97, z + h * 0.755, 0.006, 0.005, h * 0.045)
        for b in (-1, 0, 1):
            mid, w = b * half * 2 / 3, half / 3 - 0.030
            for leaf in (-1, 1):
                lc, lw = mid + leaf * w / 2, w / 2 - 0.004
                lo, hi, sill = z + 0.03, z + h * 0.69, z + h * 0.25
                F.box(dark_red, wall - 0.004, lc, (lo + sill) / 2, 0.010, lw, (sill - lo) / 2)
                F.box(red, wall + 0.007, lc, (lo + sill) / 2, 0.004, lw * 0.70, (sill - lo) / 2 * 0.62)
                F.box(paper, wall - 0.010, lc, (sill + hi) / 2, 0.003, lw, (hi - sill) / 2)
                for sg in (-1, 1):
                    F.box(red, wall, lc + sg * lw, (lo + hi) / 2, 0.012, 0.008, (hi - lo) / 2)
                for zz in (lo, sill, hi):
                    F.box(red, wall, lc, zz, 0.012, lw, 0.009)
                for j in (1, 2):
                    F.box(red, wall + 0.001, lc + (j / 3 * 2 - 1) * lw, (sill + hi) / 2, 0.005, 0.0042, (hi - sill) / 2)
                rows_ = 7 if n < 2 else 6
                for j in range(1, rows_):
                    F.box(red, wall + 0.001, lc, mix(sill, hi, j / rows_), 0.005, lw, 0.0042)
        # --- brackets: small blocks stepping outward, cluster by cluster
        for a in np.linspace(-1, 1, 7)[:-1] if n < 2 else np.linspace(-1, 1, 6)[:-1]:
            corner = abs(abs(a) - 1) < 1e-6
            G, l0 = (Frame(TURN + k * HEX - HEX / 2), 0.0) if corner else (F, a * half)
            base = r if corner else wall
            for tier in range(4):
                zz = top + 0.112 + tier * 0.052
                reach = 0.045 + 0.062 * tier
                G.box(beam if tier % 2 else red, base + reach / 2 - 0.02, l0, zz + 0.012, reach / 2 + 0.03, 0.013, 0.014)
                arm = (0.040 + 0.022 * tier) if not corner else 0.03
                G.box(red if tier % 2 else beam, base + reach * 0.55, l0, zz + 0.014, 0.012, arm, 0.013)
                for sg in (-1, 0, 1):
                    G.box(gold, base + reach * 0.55, l0 + sg * arm * 0.92, zz + 0.036, 0.015, 0.014, 0.009, top=1.25)
                G.box(gold, base + reach, l0, zz + 0.036, 0.015, 0.015, 0.009, top=1.25)
        # --- floor and railing
        if n:
            out, rail = wall + 0.20, half * (wall + 0.20) / wall
            F.box(red, out - 0.10, 0, z - 0.012, 0.115, rail * 1.0, 0.020)
            F.box(beam, out + 0.012, 0, z - 0.050, 0.010, rail * 1.01, 0.026)
        else:
            out, rail = wall + 0.42, half * (wall + 0.42) / wall
        posts = 7
        if not (n == 0 and k == 0):
            for j in range(posts):
                a = j / (posts - 1) * 2 - 1
                big = j in (0, posts - 1)
                c = F.at(out - 0.02, a * rail * 0.985, 0)
                b = stone if n == 0 else red
                tube(b, [c + [0, 0, z], c + [0, 0, z + (0.23 if big else 0.205)]], 0.016 if big else 0.011, sides=8)
                if big or n == 0:
                    lathe(b, [(0.010, 0), (0.022, 0.012), (0.020, 0.030), (0.004, 0.045)], at=(c[0], c[1], z + (0.225 if big else 0.20)), sides=10)
            for zz, hh in ((0.045, 0.008), (0.125, 0.007), (0.195, 0.010)):
                F.box(stone if n == 0 else red, out - 0.02, 0, z + zz, 0.010, rail * 0.985, hh)
            for j in range((posts - 1) * 4):
                a = (j + 0.5) / ((posts - 1) * 4) * 2 - 1
                F.box(stone if n == 0 else red, out - 0.02, a * rail * 0.985, z + 0.085, 0.004, 0.0045, 0.036)
        # --- hip ridges: a bar that sweeps up past the corner, with small beasts on it
        qs = np.linspace(0.02, 1, 26)
        p = roof(s, F, qs, np.ones(26), 0.040)
        d = p[-1] - p[-2]
        d /= np.linalg.norm(d)
        out_ = (F.out * C30 + F.along * 0.5)
        tail = [p[-1] + out_ * x + np.array([0, 0, y]) for x, y in ((0.035, 0.026), (0.070, 0.062), (0.098, 0.108), (0.112, 0.158))]
        pts = np.concatenate([p, tail])
        rad = np.concatenate([np.full(26, 0.034), [0.032, 0.027, 0.018, 0.006]])
        tube(ridge, pts, rad, sides=8, squash=1.7)
        for j in range(5 if n < 2 else 5):
            b = roof(s, F, np.array(0.965 - 0.055 * j), np.array(1.0), 0.090)
            sz = 0.030 if j < 4 else 0.044
            lathe(ridge, [(0.35 * sz, 0), (0.62 * sz, 0.5 * sz), (0.55 * sz, 1.1 * sz), (0.30 * sz, 1.5 * sz), (0.44 * sz, 1.9 * sz), (0.30 * sz, 2.4 * sz), (0.05 * sz, 2.6 * sz)], at=b, sides=8)
        tips.append((n, k, (pts[25] + out_ * 0.02 + np.array([0, 0, -0.075])).tolist()))
        if n < 2:   # where the roof meets the next storey
            F.box(ridge, C30 * s["r0"] + 0.02, 0, z + h + s["rh"] + 0.012, 0.035, (C30 * s["r0"] + 0.05) * T30, 0.040)

# --- the top: lotus, gourd and pearl
zt = STOREYS[2]["z"] + STOREYS[2]["h"] + STOREYS[2]["rh"]
lathe(gold, [(0.15, -0.09), (0.17, -0.05), (0.12, -0.01), (0.07, 0.02), (0.13, 0.06), (0.155, 0.12), (0.12, 0.19), (0.055, 0.24), (0.075, 0.28), (0.092, 0.33), (0.07, 0.385), (0.030, 0.42), (0.045, 0.45), (0.040, 0.49), (0.012, 0.54), (0.004, 0.64)], at=(0, 0, zt), sides=28)

# --- stone foot: three courses and a stair on the near side
for a, b, c in ((1.70, -0.10, 0.10), (1.60, 0.10, 0.17), (1.66, 0.17, 0.25), (1.56, 0.25, 0.40), (1.63, 0.40, 0.46)):
    lathe(stone, [(a, b), (a, c)], flat=6, turn=TURN + HEX / 2)
F = Frame(TURN)
for j in range(7):
    F.box(stone, 1.63 * C30 + 0.05 + 0.055 * j, 0, 0.23 - 0.066 * j / 2 - 0.05 - 0.033 * j, 0.06, 0.30, 0.23 - 0.033 * j + 0.0)
for sg in (-1, 1):
    v = [F.at(1.63 * C30, sg * 0.34 + e, zz) for e in (-0.035, 0.035) for zz in (0.50, -0.10)] + [F.at(1.63 * C30 + 0.50, sg * 0.34 + e, zz) for e in (-0.035, 0.035) for zz in (0.06, -0.10)]
    stone.add(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3), (0, 4, 5, 1), (2, 3, 7, 6)])

M = dict(red=pigment("red", (168, 66, 48)), dark_red=pigment("dark_red", (104, 42, 38)), tile=pigment("tile", (56, 92, 98)), tile_top=pigment("tile_top", (92, 134, 134)), ridge=pigment("ridge", (182, 176, 146)),
         beam=pigment("beam", (58, 110, 118)), gold=pigment("gold", (206, 160, 88)), stone=pigment("stone", (172, 178, 166)), paper=pigment("paper", (255, 226, 170), through=0.72), wood=pigment("wood", (150, 72, 50)), bronze=pigment("bronze", (92, 112, 96)))
for name, bag in dict(red=red, dark_red=dark_red, tile=tile, tile_top=tile_top, ridge=ridge, beam=beam, gold=gold, stone=stone, paper=paper, wood=wood).items():
    bag.make(name, M[name], smooth=name in ("tile_top",))

# --- the rock it stands on: a level top, sheer sides, pines holding on
if not CLOSE:
    rock = pigment("rock", (108, 134, 140)); green = Plants(5); rng = np.random.default_rng(8)
    for x, y, r, h, seed, foot, flat in ((0.0, 0.35, 3.05, 3.9, 41, -4.00, True), (-2.60, 0.6, 1.00, 3.35, 42, -4.0, False), (2.70, 0.5, 0.90, 2.9, 43, -4.0, False), (1.55, -1.9, 0.80, 2.9, 44, -4.0, False), (-1.45, -1.9, 0.90, 2.5, 45, -4.0, False), (0.15, -2.35, 0.75, 1.9, 46, -4.0, False), (2.35, -1.1, 0.75, 2.2, 47, -4.0, False), (-2.75, -0.9, 0.70, 1.9, 48, -4.0, False)):
        P, crack = column(x, y, r, h, seed, foot=foot, top=1.0 if flat else 0.74, flat=flat, ledges=1 if flat else 2, rough=1.0, **(dict(grain=0.36, na=900, nz=520) if flat else {})); skin("seat%d" % seed, P, rock, crack, hue=BLUE if seed in (42, 43, 45) else GREEN)
        if flat: rim = P[int(len(P) * 0.985)]; mid = rim.mean(0); continue
        for q in ledge_spots(P, 5, seed, 0.55): green.tree(q, rng.uniform(0.32, 0.55), rng.uniform(-0.4, 0.4))
        for q in ledge_spots(P, 26, seed + 1, 0.4, 0.1): green.bush(q, rng.uniform(0.05, 0.11))
    on_rim = lambda a, f: mid + (rim[int((a % math.tau) / math.tau * len(rim)) % len(rim)] - mid) * f   # a place on the level top: f is 1 at the edge
    for a in np.linspace(math.pi * 1.0, math.pi * 2.0, 46): green.bush(on_rim(a + rng.uniform(-0.04, 0.04), rng.uniform(0.86, 0.97)) + np.array([0, 0, -0.01]), rng.uniform(0.05, 0.12))
    for a, f, s, lean in ((math.pi * 1.02, 0.90, 1.25, -0.25), (-0.03, 0.90, 0.98, 0.30), (math.pi * 0.90, 0.84, 0.80, 0.10)): green.tree(on_rim(a, f) - np.array([0, 0, 0.03]), s, lean)
    print("RIM", rim[:, 0].min().round(2), rim[:, 0].max().round(2), rim[:, 2].mean().round(2))
    green.make()

moon = sun((-0.78, 0.26, -0.57), (1, 1, 1), 3.2, 2.5, "moon")
lamps = [lamp((0, 0, s["z"] + s["h"] * 0.50), (1, 0.62, 0.26), 26 * s["r"] ** 2, 0.10, "lamp%d" % i) for i, s in enumerate(STOREYS)]
world = sky((1, 1, 1), 1.0)
bg = world.node_tree.nodes["Background"]


def only(m, l, a):
    def go():
        moon.hide_render = not m
        for x in lamps:
            x.hide_render = not l
        bg.inputs["Strength"].default_value = a
    return go


# The picture. Its measure is the building: 0 at the foot, 1 at the tip of the finial
TOP = zt + 0.64; UNIT = TOP; eye = np.array([0, -30, 0.2]); look = 2.60
box = (-0.10, 0.36, 0.40, 0.96) if CLOSE else (-0.52, 0.52, -0.62, 1.03)   # left, right, low, high
W, H = int(PX * (box[1] - box[0]) / (box[3] - box[2])), PX; setup(W, H, SPP)
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
sc = bpy.context.scene; cam = camera(eye, (0, 0, look), lens=178); sc.render.resolution_x = sc.render.resolution_y = 1000   # a square first, to measure with
bpy.context.view_layer.update()
at = lambda p: np.array(world_to_camera_view(sc, cam, Vector(p))[:2]); f0, f1 = at((0, 0, 0)), at((0, 0, TOP)); m = f1[1] - f0[1]
cx, cy = f0[0] + m * (box[0] + box[1]) / 2, f0[1] + m * (box[2] + box[3]) / 2; size = m * max(box[1] - box[0], box[3] - box[2])   # then the lens is shifted and narrowed to the part we want
cam.data.lens = 178 / size; cam.data.shift_x, cam.data.shift_y = (cx - 0.5) / size, (cy - 0.5) / size; sc.render.resolution_x, sc.render.resolution_y = W, H
name = "eave" if CLOSE else "hall"; shoot(OUT, name, {"moon": only(True, False, 0), "sky": only(False, False, 1.0), "lamp": only(False, True, 0)})
unit = lambda p: [round(float(c), 4) for c in ((at(p) - 0.5) * np.array([box[1] - box[0], box[3] - box[2]]) + np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2]))]
json.dump(dict(box=box, tips=[(n, k, *unit(p)) for n, k, p in tips], size=[W, H]), open(os.path.join(OUT, name + ".json"), "w")); print("FACES", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
