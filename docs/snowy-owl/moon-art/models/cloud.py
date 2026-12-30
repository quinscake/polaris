"""One bank of clouds. blender -b --factory-startup --python cloud.py -- OUT NAME PIXELS SAMPLES"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; import numpy as np
from kit import *; from rock import noise3, fbm, smooth
OUT, NAME, PX, SPP = sys.argv[sys.argv.index("--") + 1:][:4]; PX, SPP = int(PX), int(SPP); bpy.ops.wm.read_factory_settings(use_empty=True)
# Each cloud faces the moon with a steep side (right) and trails off on the other. crest: its outline, from left to right. big: the size of its great heads
BANKS = {
  "tower": dict(w=1.18, h=0.95, big=0.170, seed=4, crest=[(0, .05), (.12, .20), (.26, .44), (.38, .70), (.50, .97), (.60, 1.0), (.70, .80), (.80, .62), (.90, .36), (1, .10)], rows=4),
  "bank": dict(w=1.36, h=0.56, big=0.135, seed=9, crest=[(0, .04), (.14, .20), (.30, .50), (.42, .62), (.54, .98), (.64, .92), (.76, .66), (.88, .42), (1, .08)], rows=3),
  "low": dict(w=1.90, h=0.26, big=0.085, seed=15, crest=[(0, .02), (.12, .22), (.28, .50), (.42, .84), (.52, .74), (.66, 1.0), (.80, .62), (.92, .34), (1, .04)], rows=2)}
m = BANKS[NAME]; rng = np.random.default_rng(m["seed"]); H = []; cu, cv = np.array(m["crest"]).T; crest = lambda u: m["h"] * np.interp(u, cu, cv)
for j in range(m["rows"]):   # rows of great round heads; each row stands lower, and well in front of the one before
    f = j / m["rows"]; x = 0.05 + 0.05 * (j % 2); end = 0.97 - rng.uniform(0.0, 0.10)
    while x < end:
        r = m["big"] * rng.uniform(0.70, 1.15) * (0.42 + 0.58 * min(1, crest(x) / m["h"] * 1.5)); H.append(((x - 0.5) * m["w"], -1.5 * f * m["big"] * 2 + rng.uniform(-0.25, 0.25) * m["big"], max(0.15 * r, crest(x) * (1 - f) - 0.80 * r), r, 0)); x += r * rng.uniform(1.05, 1.45) / m["w"]
for (x, y, z, r, l) in list(H):   # what they stand on: the body below each, out of sight or in shade
    while z > 0.9 * r: z -= 0.85 * r; H.append((x + rng.uniform(-0.25, 0.25) * r, y + 0.25 * r, z, r * 1.08, 2))
for (x, y, z, r, l) in [q for q in H if q[4] == 0]:   # smaller ones crowd around the crown of each
    for _ in range(rng.integers(5, 9)):
        a = rng.uniform(-0.20, math.pi + 0.20); e = rng.uniform(-1.05, 0.20); q = r * rng.uniform(0.36, 0.62); d = r * rng.uniform(0.76, 0.96); H.append((x + math.cos(a) * math.cos(e) * d, y + math.sin(e) * d, z + math.sin(a) * math.cos(e) * d, q, 1))
H = np.array([q for q in H if q[2] > -0.4 * q[3]]); print("HEADS", len(H))
# all heads together become one body, with a skin of its own
C, R = H[:, :3], H[:, 3]; vox = (0.0052 if NAME != "low" else 0.0048) * (1.6 if PX < 600 else 1); bm = Bag()
for i, (x, y, z, r, l) in enumerate(H):
    n, k = (28, 44) if r > 0.05 else (16, 26); th, ph = np.meshgrid(np.linspace(0, math.pi, n), np.arange(k) / k * math.tau, indexing="ij"); u = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], -1); lump = 1 + 0.09 * noise3(u * 1.3 + i * 3.7, 5); v = np.array([x, y, z]) + u * (r * lump)[..., None] * np.array([1.08, 1, 0.93])
    bm.add(v.reshape(-1, 3), [(i_ * k + q, i_ * k + (q + 1) % k, (i_ + 1) * k + (q + 1) % k, (i_ + 1) * k + q) for i_ in range(n - 1) for q in range(k)])
mat = bpy.data.materials.new("cloud"); t = mat.node_tree; b = t.nodes.get("Principled BSDF") or t.nodes.new("ShaderNodeBsdfPrincipled"); out = next((x for x in t.nodes if x.type == "OUTPUT_MATERIAL"), None) or t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(b.outputs[0], out.inputs[0])
b.inputs["Base Color"].default_value = (0.92, 0.92, 0.92, 1); b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0; b.inputs["Subsurface Weight"].default_value = 1; b.inputs["Subsurface Radius"].default_value = (1.0, 0.78, 0.60); b.inputs["Subsurface Scale"].default_value = 0.085
for aov in ("piece", "paint", "crack"):
    o = t.nodes.new("ShaderNodeOutputAOV"); o.aov_name = aov; at = t.nodes.new("ShaderNodeAttribute"); at.attribute_name = aov; t.links.new(at.outputs["Color"], o.inputs["Color"])
ob = bm.make("cloud", mat); mod = ob.modifiers.new("skin", "REMESH"); mod.mode, mod.voxel_size, mod.adaptivity = "VOXEL", vox, 0; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); bpy.data.objects.remove(ob)
n = len(me.vertices); p = np.empty(n * 3); me.vertices.foreach_get("co", p); p = p.reshape(-1, 3); no = np.empty(n * 3); me.vertices.foreach_get("normal", no); no = no.reshape(-1, 3)
# the displacement map: round puffs with creases between them, in two sizes. Few of them on the shaded lower parts, more on the crowns
best = np.full(n, -1e9); who = np.zeros(n, int)
for i in np.argsort(-R): d = R[i] * 1.02 - np.linalg.norm((p - C[i]) / np.array([1.08, 1, 0.93]), axis=1); k = d > best; best[k] = d[k]; who[k] = i
g = m["big"] / 0.15; crown = smooth(no[:, 2], -0.35, 0.55); bend = p + 0.02 * g * np.stack([fbm(p * 7 / g + a, 40 + a, 2) for a in range(3)], -1); one, two = np.abs(noise3(bend * 8.5 / g, 3)), np.abs(noise3(bend * 21 / g + 7, 4))
push = g * (0.050 * (np.minimum(one, 0.42) - 0.15) + 0.016 * (np.minimum(two, 0.45) - 0.15) * crown) * (0.35 + 0.65 * crown); crease = (1 - smooth(one, 0.0, 0.055)) * crown; p2 = p + no * push[:, None]; me.vertices.foreach_set("co", p2.ravel()); me.materials.clear(); me.materials.append(mat); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
rs = np.random.default_rng(1).random((len(R), 3))
for name, val in (("crack", np.stack([crease, R[who] / R.max(), crown, np.ones(n)], -1)), ("piece", np.concatenate([rs[who], np.ones((n, 1))], 1)), ("paint", np.ones((n, 4)))): a = me.attributes.new(name, "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", val.astype(np.float32).ravel())
me.update(); ob = bpy.data.objects.new("cloud", me); bpy.context.scene.collection.objects.link(ob); print("SKIN", n)
x0, x1, z0, z1 = -m["w"] / 2 - 0.14, m["w"] / 2 + 0.14, -0.03, m["h"] + 0.13
back = sun((-0.10, -0.68, -0.72), (1, 1, 1), 5.0, 6, "back"); side = sun((-0.72, 0.36, -0.60), (1, 1, 1), 3.0, 6, "side"); world = sky((1, 1, 1), 1.0); bg = world.node_tree.nodes["Background"]
def only(a, c, e):
    def go(): back.hide_render, side.hide_render = not a, not c; bg.inputs["Strength"].default_value = e
    return go
W, HH = PX, int(PX * (z1 - z0) / (x1 - x0)); setup(W, HH, SPP); camera(((x0 + x1) / 2, -9, (z0 + z1) / 2 - 0.3), ((x0 + x1) / 2, 0, (z0 + z1) / 2), ortho=max(x1 - x0, z1 - z0)); shoot(OUT, NAME, {"back": only(1, 0, 0), "side": only(0, 1, 0), "sky": only(0, 0, 1.0)}); import json; json.dump(dict(box=(x0, x1, z0, z1)), open(os.path.join(OUT, NAME + ".json"), "w"))
