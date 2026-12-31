"""The far end of the hall: lattice doors on both sides, and in the middle the altar behind a gilded screen, with drawn curtains. back.py -- OUT HEIGHT SAMPLES"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hall import *
bpy.ops.wm.read_factory_settings(use_empty=True); B = {k: Bag() for k in ("red", "deep", "gold", "teal", "green", "wood", "stone", "paper", "cloth", "drape", "dark", "wax")}; F = Frame(-math.pi / 2)
F.box(B["dark"], -1.6, 0, 3.2, 0.02, 12.2, 3.2); F.box(B["stone"], 0.15, 0, 0.05, 0.6, 12.2, 0.05)
for x in (-10.6, -7.0, -3.4, 3.4, 7.0, 10.6): tube(B["red"], [(x, -0.10, 0.1), (x, -0.10, 5.2)], 0.20, sides=30); lathe(B["stone"], [(0.32, 0.1), (0.30, 0.25), (0.24, 0.32)], at=(x, -0.10, 0), sides=30); lathe(B["teal"], [(0.206, 4.3), (0.206, 4.75)], at=(x, -0.10, 0), sides=30); [lathe(B["gold"], [(0.21, q), (0.222, q + 0.02), (0.21, q + 0.04)], at=(x, -0.10, 0), sides=30) for q in (4.27, 4.74)]
for x in (-8.8, -5.2, 5.2, 8.8, 0): half = 1.6 if x else 3.2; F.box(B["teal"], 0.05, x, 5.0, 0.12, half, 0.20); F.box(B["gold"], 0.172, x, 5.0, 0.004, half * 0.36, 0.12); F.box(B["teal"], 0.177, x, 5.0, 0.004, half * 0.34, 0.095); [F.box(B["green"], 0.172, x + s * half * 0.70, 5.0, 0.004, half * 0.22, 0.12) for s in (-1, 1)]; [F.box(B["gold"], 0.16, x, 5.0 + q, 0.012, half, 0.012) for q in (-0.19, 0.19)]
for x in (-8.8, -5.2, 5.2, 8.8):   # four doors in each bay: panel below, lattice and paper above, a band of lattice over them
    F.box(B["red"], 0, x, 4.28, 0.06, 1.6, 0.05); F.box(B["paper"], -0.03, x, 4.54, 0.004, 1.58, 0.22); [F.box(B["deep"], 0, x + (j / 24 - 0.5) * 3.1, 4.54, 0.012, 0.010, 0.22) for j in range(25)]; F.box(B["deep"], 0, x, 4.54, 0.014, 1.58, 0.012)
    for j in range(4):
        c = x + (j - 1.5) * 0.79; lw = 0.375; F.box(B["deep"], 0.0, c, 0.72, 0.03, lw, 0.60); F.box(B["red"], 0.035, c, 0.72, 0.012, lw * 0.74, 0.40); F.box(B["gold"], 0.046, c, 0.72, 0.004, lw * 0.66, 0.35); F.box(B["wood"], 0.049, c, 0.72, 0.004, lw * 0.62, 0.332); g2 = np.meshgrid(np.linspace(-1, 1, 90), np.linspace(-1, 1, 80), indexing="ij"); h2 = scroll(g2[0] * 0.5 + 0.5, g2[1] * 0.5 + 0.5); sheet(B["wood"], np.stack([c + g2[0] * lw * 0.58, -0.054 - 0.022 * h2, 0.72 + g2[1] * 0.31], -1)); F.box(B["paper"], -0.02, c, 2.78, 0.004, lw, 1.42)
        for s in (-1, 1): F.box(B["red"], 0.01, c + s * lw, 2.17, 0.035, 0.026, 2.07)
        for q in (1.33, 4.20): F.box(B["red"], 0.01, c, q, 0.035, lw, 0.030)
        for k in range(1, 5): F.box(B["deep"], 0.004, c + (k / 5 * 2 - 1) * lw, 2.78, 0.014, 0.011, 1.42)
        for k in range(1, 18): F.box(B["deep"], 0.004, c, 1.36 + 2.84 * k / 18, 0.014, lw, 0.011)
# the gilded screen: an opening with shoulders, clouds carved all around it
n, m = 420, 300; x, z = np.meshgrid(np.linspace(-3.2, 3.2, n), np.linspace(1.0, 4.80, m), indexing="ij"); wide = 2.25 - 0.55 * ease(z, 3.35, 3.95) - 0.25 * ease(z, 2.6, 2.9); top = 4.18 + 0.10 * np.cos(x * 5); hole = np.minimum(wide - np.abs(x), top - z); solid = hole < 0; h = scroll(x * 0.62 + 0.5, (z * 0.62) % 1) * ease(-hole, 0.04, 0.10); P = np.stack([x, -0.02 - 0.05 * h, z], -1); idx = np.arange(n * m).reshape(n, m); keep = solid[:-1, :-1] & solid[1:, :-1] & solid[:-1, 1:] & solid[1:, 1:]; q = np.argwhere(keep); B["gold"].add(P.reshape(-1, 3), [(idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]) for i, j in q])
F.box(B["deep"], -0.10, 0, 4.52, 0.02, 3.2, 0.30); [F.box(B["deep"], -0.10, s * 2.8, 2.6, 0.02, 0.42, 1.8) for s in (-1, 1)]
# curtains, held to the sides
for s in (-1, 1):
    u, v = np.meshgrid(np.linspace(0, 1, 160), np.linspace(0, 1, 120), indexing="ij"); wd = 1.75 - 1.15 * ease(v, 0.0, 0.62) + 0.32 * ease(v, 0.62, 1.0); P = np.stack([s * (2.30 - u * wd), -0.55 * 0 + 0.35 + 0.075 * np.abs(np.sin(u * 17 + 0.5 * v)) ** 0.7, 4.30 - 3.3 * v], -1); sheet(B["drape"], P); tube(B["gold"], [(s * (2.30 - t * 0.62), 0.24, 2.26 - 0.10 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 14)], 0.035, sides=8)
# the altar: steps, a long table with an embroidered cloth, candles, vases, and the tablet in its gilded frame
for j in range(3): F.box(B["stone"], 0.55 - 0.18 * j, 0, 0.16 + 0.12 * j, 0.25 + 0.0 * j, 2.6 - 0.15 * j, 0.06)
u, v = np.meshgrid(np.linspace(-1, 1, 260), np.linspace(0, 1, 60), indexing="ij"); P = np.stack([u * 1.75, -0.36 - 0.02 * np.abs(np.sin(u * 30)) * v, 1.42 - 0.92 * v], -1); sheet(B["cloth"], P); h = scroll(u * 2.0, np.clip((v - 0.25) / 0.6, 0, 1)) * (v > 0.25) * (v < 0.85); Pg = P.copy(); Pg[..., 1] += 0.010 - 0.022 * h; sheet(B["gold"], Pg); F.box(B["red"], 0.12, 0, 1.45, 0.28, 1.9, 0.035); F.box(B["gold"], 0.405, 0, 1.45, 0.004, 1.9, 0.018)
for s in (-1, 1):
    for q, hh in ((1.45, 0.34), (1.15, 0.26)): lathe(B["gold"], [(0.10, 0), (0.05, 0.04), (0.025, 0.16), (0.07, 0.20), (0.02, 0.22)], at=(s * q, -0.15, 1.485), sides=20); lathe(B["wax"], [(0.026, 0.22), (0.024, 0.22 + hh)], at=(s * q, -0.15, 1.485), sides=16)
    lathe(B["teal"], [(0.07, 0), (0.13, 0.12), (0.12, 0.24), (0.05, 0.34), (0.08, 0.40)], at=(s * 0.78, -0.12, 1.485), sides=24)
F.box(B["gold"], -0.55, 0, 2.55, 0.05, 0.42, 0.85, top=0.92); F.box(B["deep"], -0.49, 0, 2.52, 0.02, 0.30, 0.68); F.box(B["red"], -0.46, 0, 2.50, 0.02, 0.17, 0.55); lathe(B["gold"], [(0.30, -0.02), (0.34, 0.06), (0.10, 0.20), (0.02, 0.34)], at=(0, 0.55, 3.38), sides=30)
glows = [lamp((s * q, -0.40, 1.485 + 0.30 + h), (1, 0.60, 0.26), 22, 0.05, "c%d%d" % (s, i)) for s in (-1, 1) for i, (q, h) in enumerate(((1.45, 0.34), (1.15, 0.26)))] + [lamp((0, 0.1, 1.9), (1, 0.55, 0.22), 14, 0.2, "deep")]
dawn = lamp((0, 0, 0), (1, 1, 1), 0, 1, "none"); door = sun((0, -1, -0.10), (1, 0.9, 0.72), 4.0, 20, "door")   # first light behind the paper of the doors
def candle(on):
    for l in glows: l.hide_render = not on
finish(B, paints(paper=pigment("paper", (232, 214, 170), through=0.75), cloth=(150, 34, 30), drape=(132, 34, 32), dark=(26, 18, 18), wax=(196, 44, 34)), smooth=("drape", "gold", "stone", "red"))
snap("back", (-12.0, 12.0, 0.0, 5.3), pitch=4, far=60, lamp_from=((0.0, 0.62, -0.78), 40), extra={"candle": candle, "door": lambda on: setattr(door, "hide_render", not on)})
