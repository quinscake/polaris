"""A stand of red candles. The flame's light goes into the wax and comes out again around it (subsurface scattering, Cycles' own). candles.py -- OUT HEIGHT SAMPLES"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hall import *
bpy.ops.wm.read_factory_settings(use_empty=True); B = {k: Bag() for k in ("iron", "gold", "wick", "wax")}; g = np.random.default_rng(11)
SPOTS = [(-0.42, 0, 1.00, 0.27), (-0.21, 0.05, 1.10, 0.36), (0.0, 0, 1.22, 0.30), (0.21, 0.05, 1.10, 0.22), (0.42, 0, 1.00, 0.33)]; tips = []
lathe(B["iron"], [(0.24, 0.0), (0.26, 0.02), (0.22, 0.05), (0.09, 0.08), (0.035, 0.14), (0.028, 0.45), (0.048, 0.50), (0.028, 0.55), (0.024, 0.86), (0.045, 0.90), (0.024, 0.94), (0.022, 1.18)], sides=40)
for x, y, z, h in SPOTS:
    if x: tube(B["iron"], [(0, 0, 0.72 + 0.1 * (abs(x) < 0.3)), (x * 0.45, y * 0.4, 0.70 + 0.1 * (abs(x) < 0.3)), (x * 0.92, y, 0.80 + 0.1 * (abs(x) < 0.3)), (x, y, z - 0.01)], 0.013, sides=10)
    lathe(B["iron"], [(0.012, z - 0.03), (0.075, z - 0.006), (0.088, z + 0.012), (0.080, z + 0.010), (0.010, z)], at=(x, y, 0), sides=36); lathe(B["gold"], [(0.086, z + 0.010), (0.091, z + 0.016), (0.084, z + 0.018)], at=(x, y, 0), sides=36)
    m, n = 72, 90; a = np.arange(m) / m * TAU; q = np.linspace(0, 1, n); runs = sum(np.exp(-((((a - c + math.pi) % TAU) - math.pi) / w) ** 2)[None] * ease(q, b, b + 0.12)[:, None] * k * (1 + 1.1 * np.exp(-((q - b - 0.05) / 0.05) ** 2))[:, None] for c, w, b, k in [(g.uniform(0, TAU), 0.16, g.uniform(0.15, 0.7), 0.0065) for _ in range(9)])
    R = 0.034 * (1 - 0.10 * q)[:, None] + runs; R[-3:] *= np.array([0.97, 0.80, 0.55])[:, None]; Z = z + 0.012 + h * q; Z = np.broadcast_to(Z[:, None], R.shape).copy(); Z[-1] -= 0.010; Z[-3:] += 0.006 * np.sin(a * 2 + g.uniform(0, 6)); P = np.stack([x + R * np.cos(a), y + R * np.sin(a), Z], -1); P = np.concatenate([P, np.broadcast_to(np.array([x, y, z + h]), (1, m, 3))]); sheet(B["wax"], P, closed=True)
    tube(B["wick"], [(x, y, z + h), (x + 0.002, y, z + h + 0.022), (x + 0.006, y, z + h + 0.030)], 0.0026, sides=6); tips.append((x, round(z + h + 0.030, 4)))
wax = pigment("wax", (196, 44, 34)); t = wax.node_tree; out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); s = t.nodes.new("ShaderNodeSubsurfaceScattering"); s.inputs["Color"].default_value = (0.80, 0.10, 0.05, 1); s.inputs["Radius"].default_value = (1.0, 0.32, 0.12); s.inputs["Scale"].default_value = 0.055; t.links.new(s.outputs[0], out.inputs["Surface"])
flames = [lamp((x, y - 0.004, z + 0.026), (1, 0.62, 0.28), 0.9, 0.010, "flame%d" % i) for i, ((x, z), (_, y, _, _)) in enumerate(zip(tips, SPOTS))]
def fire(on):
    for f in flames: f.hide_render = not on
finish(B, paints(iron=(70, 58, 50), wick=(40, 30, 28), wax=wax), smooth=("wax", "iron", "gold")); snap("candles", (-0.56, 0.56, -0.04, 1.62), pitch=-3, extra={"flame": fire}, note=dict(tips=tips))
