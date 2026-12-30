"""The full moon as a painting. Seas and craters stand in their true places (in degrees east and north); a height map raises rims and sinks floors, and slanting light shows them."""
import sys, numpy as np
from ink import *
def paint_moon(P=900):   # P: its width in pixels
    R = P / 2.04; yy, xx = np.mgrid[0:P, 0:P].astype(np.float32); X, Y = (xx - P / 2 + .5) / R, -(yy - P / 2 + .5) / R; r2 = X * X + Y * Y; disc = r2 < 1; Z = np.sqrt(np.clip(1 - r2, 0, 1)); V = np.stack([X, Y, Z], -1)
    def at(e, n): e, n = np.radians(e), np.radians(n); return np.array([np.cos(n) * np.sin(e), np.sin(n), np.cos(n) * np.cos(e)])
    def far(e, n): return np.arccos(np.clip(V @ at(e, n), -1, 1))   # how far each point is, along the ground, in moon radii
    KM = 1 / 1737.4; n_ = lambda size, seed, o=4: noise(P, P, size * P / 1100, seed, o); warp = 0.24 * n_(170, 1) + 0.13 * n_(60, 2) + 0.045 * n_(20, 3)
    # seas: east, north, half width in km, depth of the wash
    SEAS = [(-16, 33, 560, 1.0), (17.5, 28, 335, 1.0), (31, 8.5, 400, 1.0), (59, 17, 235, 1.0), (51, -7.8, 330, .85), (35.5, -15.2, 165, .9), (-16.6, -21, 330, .85), (-38.6, -24.4, 200, 1.0), (-23, -10, 215, .8), (-31, 7.5, 250, .8), (3.6, 13.3, 130, .55), (-9, 11, 150, .55), (-3, 5, 150, .35), (1, 2, 120, .40), (-50, 12, 430, .85), (-56, 32, 400, .8), (-62, 50, 260, .6), (-48, -4, 300, .8), (-60, 20, 330, .7), (-34, 53, 150, .55), (-24, 56, 200, .62), (-12, 58, 200, .62), (0, 58, 200, .62), (12, 58, 200, .62), (24, 56, 190, .60), (36, 53, 150, .55), (24, 18, 200, .9), (43, 1, 230, .8), (-28, 18, 300, .9), (68, -2, 120, .5), (81, 13, 120, .5), (86, -2, 130, .5)]
    sea = np.zeros((P, P))
    for e, n, a, s in SEAS: d = far(e, n) / (a * KM); sea = 1 - (1 - sea) * (1 - s * step(1 - d + 1.0 * warp, -0.22, 0.30))
    for e, n, a, s in ((-31.5, 44.1, 125, .95), (38, 36, 90, .30)): sea = np.maximum(sea, s * step(1 - far(e, n) / (a * KM) + 0.6 * warp, -0.05, 0.1))
    for e, n, a in ((-2, 20, 150), (8, 14, 40), (-3, 41, 130), (25, 40, 180), (2, -10, 300)): sea = sea * (1 - 0.8 * step(1 - far(e, n) / (a * KM) + 1.4 * warp, 0.0, 0.3))   # the highlands between them
    # craters: east, north, width in km, how bright its rays are, how dark its floor is
    NAMED = [(-11.4, -43.3, 86, 1.0, 0), (-20.1, 9.6, 96, .8, 0), (-38, 8.1, 32, .6, 0), (-47.4, 23.7, 40, .8, 0), (-9.4, 51.6, 101, 0, .8), (-14.4, -58.4, 231, 0, 0), (61, -8.9, 132, .3, 0), (60.4, -25.3, 177, 0, 0), (26.4, -11.4, 110, .2, 0), (24, -13.2, 98, 0, 0), (-1.8, -9.3, 154, 0, .2), (-2.8, -13.7, 111, 0, .1), (-1.9, -18.2, 97, 0, 0), (-39.9, -17.6, 110, 0, .1), (-68.3, -5.5, 173, 0, .8), (46.8, 16.1, 28, .5, 0), (17.4, 50.2, 87, 0, 0), (44, 46.7, 70, 0, 0), (57, 27.7, 126, 0, .3), (39, 47, 80, 0, 0), (14, -41.7, 114, 0, 0), (6, -41, 126, 0, 0), (-22.2, -49.6, 145, 0, 0), (-6.2, -50.5, 194, 0, 0), (4, -33, 130, 0, 0), (23.3, -21.2, 128, 0, 0), (54.2, -32.5, 72, .5, 0), (-55, -51.8, 187, 0, .1), (-54.7, -44.3, 212, 0, .4), (-4.0, 29.7, 81, 0, .4), (1.6, 33.9, 55, 0, 0), (4, 41.7, 0.1, 0, 0), (-7.7, 32.4, 20, 0, 0), (-11.3, 14.5, 58, .1, 0), (15.4, 16.5, 27, .2, 0), (30, -25, 90, 0, 0), (12, -5, 60, 0, 0), (20, -30, 70, 0, 0), (10, -26, 100, 0, 0), (35, -43, 95, 0, 0), (44, -35, 80, 0, 0), (0, -70, 110, 0, 0), (20, -62, 90, 0, 0), (-35, -65, 120, 0, 0), (30, 66, 80, 0, 0), (-60, 66, 90, 0, 0)]
    rng = np.random.default_rng(11); MANY = []
    for _ in range(620):   # and the countless small ones, more of them on the bright land
        v = rng.standard_normal(3); v /= np.linalg.norm(v); v[2] = abs(v[2]); px, py = int(v[0] * R + P / 2), int(P / 2 - v[1] * R); w = 14 * rng.pareto(1.6) + 12
        if w < 110 and rng.random() > 0.86 * sea[np.clip(py, 0, P - 1), np.clip(px, 0, P - 1)]: MANY.append((np.degrees(np.arctan2(v[0], v[2])), np.degrees(np.arcsin(v[1])), w, 0, 0))
    H = 0.0042 * n_(130, 21, 3) * (1 - sea) + 0.0010 * n_(40, 22, 3) * (1 - 0.8 * sea) - 0.0030 * blur(sea, 6 * P / 1100); rays, dark = np.zeros((P, P)), np.zeros((P, P))
    for e, n, w, ray, floor in NAMED + MANY:
        c, a = at(e, n), w / 2 * KM; q = c[:2] * R; b = int(min(P, (a * 2.6) * R + 4)); x0, x1, y0, y1 = max(0, int(q[0] + P / 2 - b)), min(P, int(q[0] + P / 2 + b)), max(0, int(P / 2 - q[1] - b)), min(P, int(P / 2 - q[1] + b))
        if x1 <= x0 or y1 <= y0: continue
        box = (slice(y0, y1), slice(x0, x1)); d = np.arccos(np.clip(V[box] @ c, -1, 1)) / a * (1 + 0.5 * warp[box]); deep = 0.0082 * a ** 0.62 * (1.0 if w > 60 else 0.62); H[box] += deep * (0.62 * np.exp(-((d - 1) / 0.16) ** 2) + 0.30 * np.exp(-((d - 1) / 0.42) ** 2) * (d > 1) - 0.85 * step(1 - d, 0.02, 0.30) + (0.55 * np.exp(-(d / 0.16) ** 2) if 45 < w < 130 else 0)); dark[box] = np.maximum(dark[box], floor * step(1 - d, 0.05, 0.2))
        if ray:
            d = far(e, n); u = np.stack([-c[1], c[0], 0 * c[0]]); u = u / (np.linalg.norm(u) + 1e-9); t = np.cross(c, u); ang = np.arctan2(V @ t, V @ u); beam = sum(np.exp(-((np.angle(np.exp(1j * (ang - z)))) / wd) ** 2) * l for z, wd, l in [(rng.uniform(-np.pi, np.pi), rng.uniform(.03, .10), rng.uniform(.4, 1)) for _ in range(15)]); rays += ray * (np.exp(-(d / (2.2 * a)) ** 1.0) * 0.9 + np.clip(beam, 0, 1.2) * np.exp(-d / (0.55 if ray > .9 else 0.22)) * step(d, a * 0.9, a * 1.6) * (0.65 + 0.6 * n_(26, 31)))
    H = blur(H, 1.1 * P / 1100); gx, gy = np.gradient(H, axis=1) * R, -np.gradient(H, axis=0) * R; m = V - np.stack([gx, gy, 0 * gx], -1) * 1.5; m /= np.linalg.norm(m, axis=-1, keepdims=True) + 1e-9
    L = np.array([0.46, 0.34, 0.82]); L /= np.linalg.norm(L); shine = np.clip(m @ L, 0, 1); flat = np.clip(V @ L, 0, 1); relief = np.clip((shine - flat) * 1.0, -0.5, 0.5)
    # the painting: silk left bare, a few pale washes for the seas, a touch of ink in the hollows
    C = lambda *c: np.array(c, float) / 255; base = np.broadcast_to(C(247, 236, 208), (P, P, 3)).copy(); lay = lambda c, col, k: c + (col - c) * np.clip(k, 0, 1)[..., None]; pool = blur(sea, 3 * P / 1100)
    c = lay(base, C(206, 200, 178), 0.72 * step(pool, 0.05, 0.75)); c = lay(c, C(160, 166, 160), 0.62 * step(pool + 0.34 * n_(90, 41), 0.45, 1.10)); edge = np.clip(pool - blur(pool, 12 * P / 1100), 0, 1); c = lay(c, C(140, 148, 146), 0.9 * edge); c = lay(c, C(150, 154, 148), 0.55 * dark)
    c = lay(c, C(255, 251, 236), 0.92 * np.clip(rays, 0, 1)); c = lay(c, C(132, 126, 114), np.clip(-relief * 2.0, 0, 0.46)); c = lay(c, C(255, 253, 242), np.clip(relief * 1.9, 0, 0.60)); limb = np.sqrt(np.clip(r2, 0, 1)); c = lay(c, C(226, 188, 126), 0.30 * step(limb, 0.55, 1.0) + 0.18 * (1 - flat) * step(limb, .3, 1)); c = c * (1 + 0.020 * n_(60, 43) + 0.010 * n_(9, 44, 2))[..., None]
    return c, np.clip((1 - np.sqrt(r2)) * R + 0.5, 0, 1)
