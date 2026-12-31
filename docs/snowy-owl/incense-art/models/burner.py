"""The bronze burner on three legs: thunder pattern, clouds and the sign for writing pressed out of its wall. Three sticks stand in the ash. burner.py -- OUT HEIGHT SAMPLES"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hall import *
bpy.ops.wm.read_factory_settings(use_empty=True); B = {k: Bag() for k in ("bronze", "dark", "gold", "ash", "stick", "bamboo", "stone")}
r, z, a = turned([(0.05, 0.47), (0.22, 0.475), (0.36, 0.52), (0.455, 0.61), (0.490, 0.72), (0.485, 0.83), (0.450, 0.92), (0.420, 0.965), (0.425, 1.00), (0.475, 1.035), (0.515, 1.05), (0.520, 1.085), (0.490, 1.095)], 420, 1500)
band = lambda lo, hi: (z >= lo) & (z <= hi); v = lambda lo, hi: ((z - lo) / (hi - lo))[:, None]; soft = lambda lo, hi, e=0.008: (ease(z, lo, lo + e) * (1 - ease(z, hi - e, hi)))[:, None]
front = np.abs(((a + math.pi / 2 + math.pi) % TAU) - math.pi)   # 0 in the middle of the side we see
h = 0.016 * thunder(a[None] * 44 / TAU, v(0.865, 0.930)) * soft(0.865, 0.930) + 0.010 * soft(0.845, 0.857) + 0.010 * soft(0.938, 0.950)
field = ease(front, 0.40, 0.46)[None]; h = h + 0.020 * scroll(a[None] * 5 / TAU + 0.25, v(0.545, 0.835)) * soft(0.545, 0.835, 0.02) * field + 0.012 * thunder(a[None] * 70 / TAU, v(1.052, 1.083)) * soft(1.052, 1.083, 0.004)
d = np.hypot(front[None] * 0.48, (z[:, None] - 0.695) * 1.0); h = h + 0.014 * (ease(d, 0.150, 0.156) - ease(d, 0.170, 0.176)) * (front < 0.6)[None]   # a round frame for the sign
R = r[:, None] + h; sheet(B["bronze"], np.stack([R * np.cos(a), R * np.sin(a), np.broadcast_to(z[:, None], R.shape)], -1), closed=True)
# the sign 文, writing: taken from a brush typeface, laid on the round wall
t = bpy.data.curves.new("wen", "FONT"); t.body = "文"; t.size = 0.27; t.align_x, t.align_y = "CENTER", "CENTER"; t.extrude = 0.010; t.resolution_u = 6
for f in ("C:/Windows/Fonts/simkai.ttf", "C:/Windows/Fonts/STKAITI.TTF", "C:/Windows/Fonts/simsun.ttc", "/System/Library/Fonts/Supplemental/Songti.ttc"):
    if os.path.exists(f): t.font = bpy.data.fonts.load(f); print("FONT", f); break
o = bpy.data.objects.new("wen", t); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = np.array([w.co[:] for w in m.vertices]); q[:, :2] -= (q[:, :2].min(0) + q[:, :2].max(0)) / 2
rr = np.interp(q[:, 1] + 0.695, z, r) + 0.004 + q[:, 2]; b = -math.pi / 2 + q[:, 0] / 0.48; B["gold"].add(np.stack([rr * np.cos(b), rr * np.sin(b), q[:, 1] + 0.695], -1), [tuple(p.vertices) for p in m.polygons]); bpy.data.objects.remove(o)
# inside: dark wall, ash heaped a little in the middle
lathe(B["dark"], [(0.488, 1.094), (0.450, 1.06), (0.400, 1.00), (0.380, 0.95)], sides=90); g = np.random.default_rng(5); n, k = 40, 120; rad = np.linspace(0, 0.405, n); an = np.arange(k) / k * TAU; hz = 1.035 - 0.35 * rad ** 2 + 0.004 * np.sin(rad * 60)[:]; P = np.stack([rad[:, None] * np.cos(an), rad[:, None] * np.sin(an), hz[:, None] + 0.004 * g.standard_normal((n, k)) * (rad[:, None] > 0)], -1); sheet(B["ash"], P, closed=True)
# three legs with a beast's knee and claw
for j in range(3):
    c = -math.pi / 2 + (j + 0.5) * TAU / 3 + 0.0; o_ = np.array([math.cos(c), math.sin(c), 0]); s = np.linspace(0, 1, 60); out = np.interp(s, [0, .12, .3, .55, .8, .92, 1], [0.34, 0.415, 0.44, 0.385, 0.40, 0.45, 0.46]); hgt = np.interp(s, [0, 1], [0.60, 0.02]); w = np.interp(s, [0, .10, .22, .5, .78, .90, 1], [0.085, 0.118, 0.112, 0.050, 0.046, 0.070, 0.062]); p = o_[None] * out[:, None]; p[:, 2] = hgt
    A = np.linspace(0, TAU, 73)[:-1]; side = np.array([-math.sin(c), math.cos(c), 0]); cloud = scroll(np.broadcast_to(A[None] / TAU * 2, (60, 72)), np.clip(s[:, None] / 0.36, 0, 1)) * (s < 0.36)[:, None] * 0.012; toe = 0.010 * np.cos(A * 5)[None] * ease(s, 0.86, 0.94)[:, None]; W_ = w[:, None] + cloud + toe
    P = p[:, None] + side * (np.cos(A) * W_)[..., None] + o_ * (np.sin(A) * W_ * 0.85)[..., None]; sheet(B["bronze"], P, closed=True)
# two upright ears, and rings through them
for sg in (-1, 1):
    x = sg * 0.505; q = np.linspace(0, 1, 40); path = np.stack([x + sg * np.interp(q, [0, .25, .5, .75, 1], [0, 0.060, 0.075, 0.060, 0]), np.interp(q, [0, .18, .5, .82, 1], [-0.085, -0.115, 0, 0.115, 0.085]), 1.06 + 0.24 * np.sin(np.pi * q) ** 0.6], -1); tube(B["bronze"], path, 0.026, sides=14, up=(sg, 0, 0.01)); tube(B["gold"], path + np.array([0, -0.012, 0.010]), 0.017, sides=10, up=(sg, 0, 0.01))
# the sticks: bamboo feet, red above, all leaning a little
STICKS = [(-0.055, -0.03, -0.060, 0.50), (0.012, -0.05, 0.004, 0.56), (0.070, -0.02, 0.078, 0.485)]; tips = []
for x, y, lean, l in STICKS: tube(B["bamboo"], [(x, y, 1.00), (x + lean * 0.24, y, 1.03 + l * 0.24)], 0.0062, sides=10); tube(B["stick"], [(x + lean * 0.24, y, 1.03 + l * 0.24), (x + lean, y, 1.03 + l)], 0.0105, sides=12); tips.append((round(x + lean, 4), round(1.03 + l, 4)))
# a low stone step under it
F = Frame(-math.pi / 2); F.box(B["stone"], 0, 0, -0.045, 0.66, 0.66, 0.045); F.box(B["stone"], 0, 0, -0.012, 0.62, 0.62, 0.016)
finish(B, paints(bronze=(108, 92, 62), dark=(40, 32, 28), ash=(186, 176, 160), stick=(150, 46, 40), bamboo=(196, 162, 104)) | {}, smooth=("bronze", "ash", "stick", "bamboo", "dark"))
snap("burner", (-0.72, 0.72, -0.12, 1.64), pitch=-7, note=dict(tips=tips))
