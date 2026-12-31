"""A silk palace lantern: ribs, a gilded crown and foot, tassels. The light inside comes through the silk. lantern.py -- OUT HEIGHT SAMPLES"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hall import *
bpy.ops.wm.read_factory_settings(use_empty=True); B = {k: Bag() for k in ("silk", "gold", "deep", "tassel", "cord")}
r, z, a = turned([(0.150, -0.30), (0.235, -0.335), (0.300, -0.40), (0.330, -0.49), (0.330, -0.56), (0.300, -0.65), (0.235, -0.715), (0.150, -0.75)], 160, 24 * 24); rib = np.abs((a * 24 / TAU) % 1 - 0.5) * 2; sag = -0.012 * np.cos(rib * math.pi / 2)[None] * np.sin(np.linspace(0, math.pi, 160))[:, None]; R = r[:, None] + sag; sheet(B["silk"], np.stack([R * np.cos(a), R * np.sin(a), np.broadcast_to(z[:, None], R.shape)], -1), closed=True)
for j in range(24): b = (j + 0.0) / 24 * TAU; tube(B["deep"], np.stack([(r + 0.002) * math.cos(b), (r + 0.002) * math.sin(b), z], -1)[::5], 0.0032, sides=6)
for s, z0 in ((1, -0.30), (-1, -0.75)):
    lathe(B["gold"], [(0.150, z0 - 0.004 * s), (0.168, z0 + 0.004 * s), (0.168, z0 + 0.018 * s), (0.150, z0 + 0.026 * s), (0.158, z0 + 0.050 * s), (0.120, z0 + 0.066 * s), (0.060, z0 + 0.072 * s)], sides=60)
    for j in range(24): b = (j + 0.5) / 24 * TAU; lathe(B["deep"], [(0.010, 0), (0.010, 0.014)], at=(0.159 * math.cos(b), 0.159 * math.sin(b), z0 + 0.030 * s), sides=8)
lathe(B["gold"], [(0.030, -0.235), (0.045, -0.215), (0.030, -0.190), (0.012, -0.175)], sides=24); tube(B["cord"], [(0, 0, -0.18), (0, 0, 0)], 0.006, sides=8)
lathe(B["gold"], [(0.016, -0.828), (0.030, -0.845), (0.034, -0.868), (0.024, -0.890), (0.030, -0.905)], sides=24); tube(B["cord"], [(0, 0, -0.80), (0, 0, -0.84)], 0.006, sides=8); g = np.random.default_rng(2)
for j in range(70): b, q = g.uniform(0, TAU), math.sqrt(g.uniform(0, 1)); x, y = math.cos(b) * q, math.sin(b) * q; tube(B["tassel"], [(x * 0.026, y * 0.026, -0.895), (x * 0.036, y * 0.036, -1.02), (x * 0.040, y * 0.040, -1.19 - 0.02 * g.uniform())], 0.0042, sides=5)
for j in range(8):   # small tassels around the foot
    b = (j + 0.5) / 8 * TAU; c = (0.150 * math.cos(b), 0.150 * math.sin(b)); tube(B["cord"], [(*c, -0.80), (*c, -0.835)], 0.003, sides=6)
    for k in range(9): x, y = g.uniform(-1, 1, 2) * 0.010; tube(B["tassel"], [(c[0] + x * 0.4, c[1] + y * 0.4, -0.832), (c[0] + x, c[1] + y, -0.925 - 0.01 * g.uniform())], 0.0030, sides=5)
inside = lamp((0, 0, -0.55), (1, 0.66, 0.30), 26, 0.06, "inside")
finish(B, paints(silk=pigment("silk", (206, 58, 40), through=0.75), tassel=(176, 40, 34), cord=(150, 60, 44)), smooth=("silk", "gold", "tassel"))
snap("lantern", (-0.40, 0.40, -1.24, 0.02), pitch=14, extra={"glow": lambda on: setattr(inside, "hide_render", not on)})
