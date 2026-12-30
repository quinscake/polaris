"""Rock, trees, bark, buildings and bronze: one hand for all of them. paint_land.py NAME [name=value ...]"""
import sys, json, numpy as np
from ink import *
C = lambda *c: np.array(c, float) / 255
def lay(col, c, k): return col + (np.broadcast_to(c, col.shape) - col) * np.clip(k, 0, 1)[..., None]
def near(paint, c, r=0.14): return step(np.abs(paint - C(*c)).sum(-1), r, r * 0.3)
def paint_land(name, far=0.0, foot=None, seed=1, lamp=0, tall=None, line=1.0, sides=0, warm=1.0, metal=0, rim=0, folder='out'):
    """far: 0 near, 1 lost in the haze. foot: where the mist takes over, in parts of the height. lamp: lit from inside. tall: pixels a full view would have, so that lines keep their weight."""
    d = load(folder, name, ['moon', 'sky'] + (['lamp'] if lamp else [])); A = d['A']; h, w = A.shape; k = (tall or h) / 900; N_ = lambda s, i, o=3: noise(h, w, s * k + 2, seed * 31 + i, o)
    paint = np.clip(srgb(d['paint']), 0, 1); base = np.maximum(lum(d['paint']), 0.02); key, soft = lum(d['moon']) / base, np.clip(lum(d['sky']) / base, 0, 1.2); crack, s, hue = (d['crack'][..., i] for i in range(3)); n1, n2, n3 = N_(120, 1, 4), N_(9, 2, 2), N_(36, 3)
    rock, bark = near(paint, (108, 134, 140)), near(paint, (112, 88, 78)) + near(paint, (66, 56, 54)); fine = near(paint, (46, 82, 72)) + near(paint, (74, 116, 90)) + near(paint, (118, 152, 108)); y = 1 - (np.arange(h)[:, None] + 0.5) / h
    # stone blue or stone green, dark at the head and pale at the foot, changing as the brush was refilled
    t = np.clip(s + 0.16 * n1, 0, 1); green = step(hue + 0.35 * n1, 0.42, 0.62); head = mix(C(58, 98, 122), C(62, 112, 102), green); mid = mix(C(104, 142, 152), C(120, 156, 138), green); col = mix(mix(np.broadcast_to(C(176, 186, 164), (h, w, 3)), mid, step(t, 0.05, 0.45)), head, step(t, 0.50, 1.0))
    col = lay(col, C(126, 160, 128), 0.55 * step(d['N'][..., 2], 0.45, 0.75)); col = mix(np.clip(paint * np.array([1.0, 1.05, 1.0]), 0, 1), col, rock)
    lost = 0.05 + 0.10 * step(N_(90, 5, 2), 0, 0.6); w_ = lambda x, at, r=0.035: step(x + 0.035 * n3 * rock + 0.012 * n2, at - r - lost * rock, at + r + lost * rock)
    soft3 = 0.32 + 0.22 * w_(soft, 0.15) + 0.22 * w_(soft, 0.38) + 0.24 * w_(soft, 0.66); lit = 0.52 * w_(key, 0.12) + 0.48 * w_(key, 0.52)
    inner, outer = lines(d, piece=0.55, slope=0.55, near=0.012 if not lamp else 0.05); inner = inner * (1 - 0.72 * np.clip(fine, 0, 1)); crowd = blur(inner, 4 * k); inner = inner * np.clip(1.12 - 1.3 * crowd, 0.12, 1); outer = outer * (1 - 0.45 * np.clip(fine, 0, 1))
    dry = np.clip(0.72 + 0.55 * n2 + 0.35 * N_(40, 6, 2), 0, 1.1); stroke = step(crack, 0.30, 0.80) * dry * np.clip(rock + bark, 0, 1); wash = (1 + 0.09 * n1 + 0.035 * n2)[..., None]; INK = blend(C(12, 20, 32), C(120, 140, 148), far * 0.8)
    glow = 0
    if lamp: glow = np.clip(srgb(np.clip(d['lamp'] * 0.95 * lamp, 0, None)), 0, 1.15) * wash
    night = col * C(46, 64, 100) * (0.34 + 0.92 * soft3[..., None]) * wash; night = night + glow * (1 - 0.35 * np.clip(night, 0, 1))
    day = col * (C(70, 94, 128) * (0.42 + 0.80 * soft3[..., None]) + C(204, 216, 212) * lit[..., None] * 0.90 * warm) * wash + glow * 0.72
    if metal: # bronze answers the light with one clean stroke
        H = np.array([0.52, -0.62, 0.58]); H /= np.linalg.norm(H); sp = step(np.clip(d['N'] @ H, 0, 1), 0.955, 0.975); G = np.array([-0.66, -0.70, -0.10]); G /= np.linalg.norm(G); sq = step(np.clip(d['N'] @ G, 0, 1), 0.93, 0.965); day = lay(day, C(240, 244, 226), 0.75 * sp); day = lay(day, C(255, 206, 132), 0.45 * sq); night = lay(night, C(255, 196, 116), 0.80 * sq); night = lay(night, C(120, 140, 168), 0.35 * sp)
    def finish(c, a):
        for m, q in ((stroke, 0.66), (inner, 0.50), (outer, 0.82)): c = lay(c, INK, a * q * m * line)
        return c
    dark = (1 - 0.56 * stroke * line) * (1 - 0.42 * inner * line) * (1 - 0.70 * outer * line); lamps = glow * dark[..., None] if lamp else np.zeros((h, w, 3))   # the lamplight alone, behind the same ink
    night, day = finish(night, 0.85 * (1 - 0.5 * far)), finish(day, 1.0 - 0.5 * far); night, day = lay(night, C(30, 46, 72), far * np.ones((h, w))), lay(day, C(112, 144, 156), far * np.ones((h, w)))
    al = A.copy()
    if foot: al = al * step(y + 0.09 * N_(200, 8), *foot)
    if sides:   # (from, wide): below this height the flanks dissolve, more and more
        e = np.minimum(np.arange(w) + 0.5, w - np.arange(w) - 0.5)[None] / w; deep = np.clip((sides[0] - y) / sides[0], 0, 1); al = al * (1 - (deep > 0) * (1 - step(e + 0.05 * N_(150, 9), 0.0, 0.02 + sides[1] * deep)))
    if rim: al = al * step(np.minimum(np.minimum(np.arange(w) + 0.5, w - np.arange(w) - 0.5)[None] / w, np.minimum(np.arange(h) + 0.5, h - np.arange(h) - 0.5)[:, None] / h), 0, rim)
    # the hand trembles a little in the landscape; buildings are drawn along a ruler
    warp = lambda x: tremble(x, (0.35 if lamp else 1.2) * k, 46 * k, seed + 9); al = warp(al); night, day, lamps = warp(night), warp(day), np.clip(warp(lamps), 0, 1) * al[..., None]; la = np.clip(lamps.max(-1), 0, 1) ** 0.5; la = la * step(la, 0.10, 0.22)
    return dict(night=night, lit=day, a=al, lamp=lamps / np.maximum(la, 1e-3)[..., None], lamp_a=la)
def blend(a, b, k): return a + (b - a) * k
