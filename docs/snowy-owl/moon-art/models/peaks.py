"""One group of mountains. blender -b --factory-startup --python peaks.py -- OUT GROUP PIXELS SAMPLES"""
import sys, os, math, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; import numpy as np
from kit import *; from rock import *; from plants import Plants
OUT, GROUP, PX, SPP = sys.argv[sys.argv.index("--") + 1:][:4]; PX, SPP = int(PX), int(SPP); bpy.ops.wm.read_factory_settings(use_empty=True)
# x, y (away from us), radius, height, seed, shoulder, lean. green: 1 for a green rock, 0 for a blue one
GROUPS = {
  "left": dict(green="10011011001", box=(-0.32, 0.68, -0.05, 0.92), moon=(-0.78, 0.26, -0.57), cols=[(0.09, 0.14, 0.085, 0.86, 7, 0.66, 0.00), (0.175, 0.08, 0.055, 0.70, 22, 0.70, 0.02), (0.01, 0.06, 0.060, 0.66, 23, 0.72, -0.02), (-0.10, 0.02, 0.080, 0.55, 9, 0.70, -0.02), (0.245, 0.05, 0.045, 0.47, 12, 0.66, 0.02), (0.42, 0.05, 0.050, 0.46, 14, 0.62, 0.02), (0.485, 0.02, 0.036, 0.33, 25, 0.66, 0.02), (0.36, 0.02, 0.034, 0.28, 26, 0.7, -0.02), (0.575, 0.00, 0.032, 0.21, 15, 0.66, 0.02), (-0.21, -0.04, 0.075, 0.38, 16, 0.7, 0), (0.12, -0.02, 0.060, 0.36, 27, 0.74, 0.0)]),
  "right": dict(green="011000110", box=(-0.62, 0.06, -0.05, 0.62), moon=(0.70, 0.30, -0.62), cols=[(-0.06, 0.14, 0.070, 0.56, 31, 0.66, 0.00), (-0.155, 0.08, 0.052, 0.44, 32, 0.70, -0.02), (0.02, 0.04, 0.058, 0.42, 33, 0.72, 0.02), (-0.235, 0.04, 0.046, 0.32, 34, 0.68, -0.02), (-0.11, 0.00, 0.050, 0.29, 35, 0.72, 0.02), (-0.36, 0.05, 0.042, 0.255, 36, 0.62, -0.02), (-0.42, 0.02, 0.030, 0.175, 37, 0.66, -0.02), (-0.30, -0.02, 0.034, 0.185, 38, 0.7, 0.02), (-0.515, 0.00, 0.028, 0.115, 39, 0.66, -0.02)]),
}
rock = pigment("rock", (108, 134, 140)); g = GROUPS[GROUP]; x0, x1, z0, z1 = g["box"]; P_ = Plants(3); rng = np.random.default_rng(3)
for i, (x, y, r, h, seed, top, lean) in enumerate(g["cols"]):
    P, crack = column(x, y, r, h, seed, foot=-0.05, top=top, lean=lean); skin("col%d" % i, P, rock, crack, hue=GREEN if g["green"][i] == "1" else BLUE); n = int(34 * r / 0.12)
    for q in ledge_spots(P, n, seed, 0.62): P_.tree(q - np.array([0, 0, 0.004]), rng.uniform(0.020, 0.046), rng.uniform(-0.45, 0.45))
    for q in ledge_spots(P, n * 3, seed + 1, 0.45, 0.10): P_.bush(q, rng.uniform(0.004, 0.010))
P_.make()
moon = sun(g["moon"], (1, 1, 1), 3.2, 2.0, "moon"); world = sky((1, 1, 1), 1.0); bg = world.node_tree.nodes["Background"]
def only(m, a):
    def go(): moon.hide_render = not m; bg.inputs["Strength"].default_value = a
    return go
W, H = PX, int(PX * (z1 - z0) / (x1 - x0)); setup(W, H, SPP); cx, cz, D = (x0 + x1) / 2, (z0 + z1) / 2, 9.0
camera((cx, -D, cz - 0.55), (cx, 0, cz), ortho=max(x1 - x0, z1 - z0)); shoot(OUT, GROUP, {"moon": only(True, 0), "sky": only(False, 1.0)})
