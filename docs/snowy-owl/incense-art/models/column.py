"""One column of the hall: a lotus stone, red lacquer, a painted band, and brackets that step out to carry the beams. column.py -- OUT HEIGHT SAMPLES"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hall import *
bpy.ops.wm.read_factory_settings(use_empty=True); B = {k: Bag() for k in ("red", "deep", "gold", "teal", "green", "wood", "stone")}; F = Frame(-math.pi / 2)
# the stone: a square foot, a drum, and two rows of lotus petals pushed out of it
F.box(B["stone"], 0, 0, 0.05, 0.36, 0.36, 0.05); F.box(B["stone"], 0, 0, 0.115, 0.33, 0.33, 0.018)
r, z, a = turned([(0.30, 0.13), (0.335, 0.17), (0.345, 0.24), (0.30, 0.31), (0.262, 0.34), (0.285, 0.365), (0.30, 0.41), (0.268, 0.455), (0.235, 0.47)], 220, 420)
def petals(n, lo, hi, turn): k = np.clip((z - lo) / (hi - lo), 0, 1)[:, None]; x = np.abs((a * n / TAU + turn) % 1 - 0.5)[None] * 2; edge = np.sqrt(np.clip(1 - (2 * k - 1) ** 2 * 0.9, 0, 1)); d = edge - x; return (ease(d, 0, 0.10) * 0.020 + ease(d, 0.16, 0.20) * -0.006 + ease(d, 0.30, 0.9) * 0.010) * ((z > lo) & (z < hi))[:, None]
R = r[:, None] + petals(12, 0.145, 0.325, 0.0) + petals(16, 0.352, 0.462, 0.5); sheet(B["stone"], np.stack([R * np.cos(a), R * np.sin(a), np.broadcast_to(z[:, None], R.shape)], -1), closed=True)
# the shaft, a little narrower at the top; old lacquer has fine ridges where the hemp cloth shows
r, z, a = turned([(0.205, 0.46), (0.212, 1.2), (0.208, 2.8), (0.196, 4.22)], 260, 160); g = np.random.default_rng(3).standard_normal((27, 41)); fine = np.kron(g, np.ones((10, 4)))[:260, :160]; R = r[:, None] + 0.0009 * fine; sheet(B["red"], np.stack([R * np.cos(a), R * np.sin(a), np.broadcast_to(z[:, None], R.shape)], -1), closed=True)
for lo, hi in ((0.462, 0.50), (0.53, 0.545), (4.16, 4.185), (4.80, 4.83)): lathe(B["gold"], [(0.214, lo), (0.222, (lo + hi) / 2), (0.212, hi)], sides=64)
# the painted band: blue and green, with clouds in gold relief
r, z, a = turned([(0.199, 4.185), (0.199, 4.80)], 200, 720); h = scroll(a[None] * 6 / TAU, ((z - 4.22) / 0.54)[:, None]) * ((z > 4.22) & (z < 4.76))[:, None]; P = lambda k: np.stack([k * np.cos(a), k * np.sin(a), np.broadcast_to(z[:, None], h.shape)], -1); sheet(B["teal"], P(r[:, None] + 0 * h), closed=True); sheet(B["gold"], P(r[:, None] - 0.004 + 0.012 * h), closed=True)
lathe(B["red"], [(0.196, 4.83), (0.196, 5.02)], sides=48)
# the brackets: blocks and arms, tier over tier, to both sides and toward us
F.box(B["teal"], 0, 0, 5.07, 0.235, 0.235, 0.055, top=1.12); F.box(B["gold"], 0, 0, 5.13, 0.27, 0.27, 0.010)
for t in range(3):
    zz = 5.19 + t * 0.15; reach = 0.42 + 0.27 * t
    for G in (F, Frame(0)):
        G.box(B["red" if t % 2 else "teal"], 0, 0, zz, 0.052, reach, 0.052); G.box(B["gold"], 0, 0, zz - 0.046, 0.054, reach * 0.98, 0.006)
        for s in (-1, 0, 1): G.box(B["green" if t % 2 else "red"], 0, s * (reach - 0.05), zz + 0.082, 0.078, 0.070, 0.030, top=1.22); G.box(B["gold"], 0, s * (reach - 0.05), zz + 0.114, 0.098, 0.088, 0.005)
        for s in (-1, 1): tube(B["gold"], [G.at(0.056, s * (reach - 0.09 + 0.05 * math.cos(q)), zz - 0.002 + 0.03 * math.sin(q)) for q in np.linspace(-0.5, 4.6, 14)], 0.007, sides=6)
finish(B, paints(), smooth=("red", "stone", "gold")); snap("column", (-1.10, 1.10, -0.06, 5.74), pitch=6)
