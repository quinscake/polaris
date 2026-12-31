"""The burning end of a hanging coil, close up: pressed incense, a ring of ember, and the ash that still holds its shape. ember.py -- OUT HEIGHT SAMPLES"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hall import *
bpy.ops.wm.read_factory_settings(use_empty=True); B = {k: Bag() for k in ("cake", "ash", "coal")}; g = np.random.default_rng(9)
RC, RT = 0.45, 0.0080; n, m = 1500, 96; s = np.linspace(-0.055, 0.30, n)   # along the coil, in metres: the ember is at 0, ash before it
def noise1(size, seed, a, b): q = np.random.default_rng(seed).standard_normal((int(n / size) + 3, int(m / max(2, size / 6)) + 3)); i, j = np.arange(n) / size, np.arange(m) / max(2, size / 6); i0, j0 = i.astype(int), j.astype(int); f, h = i - i0, j - j0; f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h); q[:, -2:] = q[:, :2]; return ((q[i0][:, j0] * (1 - h) + q[i0][:, j0 + 1] * h) * (1 - f)[:, None] + (q[i0 + 1][:, j0] * (1 - h) + q[i0 + 1][:, j0 + 1] * h) * f[:, None]) * a + b
b = np.arange(m) / m * TAU; ash = 1 - ease(s, -0.004, 0.0015); fibre = noise1(26, 1, 0.00022, 0) + noise1(7, 2, 0.00010, 0); flake = noise1(34, 3, 0.0009, 0) + noise1(12, 4, 0.0005, 0); cracks = -0.0012 * (np.abs(np.sin(s * 420 + 2 * np.sin(s * 160)))[:, None] > 0.965); tip = np.clip((s + 0.055) / 0.012, 0, 1) ** 0.5
R = (RT * (1 - 0.10 * ash))[:, None] + fibre * (1 - ash)[:, None] + (flake + cracks) * ash[:, None]; R = R * np.maximum(tip, 0.05)[:, None]; th = s / RC; droop = -0.012 * (np.clip(-s, 0, 1) / 0.055) ** 2
C = np.stack([RC * np.sin(th), RC * (1 - np.cos(th)), 0.10 * th + droop], -1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S_ = np.cross(T, [0, 0, 1.0]); S_ /= np.linalg.norm(S_, axis=1, keepdims=True); U = np.cross(S_, T); P = C[:, None] + S_[:, None] * (np.cos(b)[None] * R)[..., None] + U[:, None] * (np.sin(b)[None] * R)[..., None]
i0, i1 = int(np.searchsorted(s, -0.0035)), int(np.searchsorted(s, 0.0030)); sheet(B["ash"], P[:i0 + 1], closed=True); sheet(B["coal"], P[i0:i1 + 1], closed=True); sheet(B["cake"], P[i1:], closed=True)
coal = pigment("coal", (255, 120, 40), glow=0.0); glow = lamp((0, -0.012, 0.0), (1, 0.42, 0.12), 0.010, 0.004, "glow"); more = [lamp((0.001, -0.004, dz), (1, 0.42, 0.12), 0.004, 0.003, "g%s" % dz) for dz in (0.012, -0.012)]
def fire(on):
    for l in [glow] + more: l.hide_render = not on
finish(B, paints(ash=(196, 190, 180), coal=coal, cake=(150, 112, 62)), smooth=("ash", "cake", "coal")); snap("ember", (-0.075, 0.225, -0.040, 0.075), pitch=0, far=3, extra={"fire": fire}, note=dict(end=[0, 0]))
