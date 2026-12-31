"""One hand for everything in the hall: lacquer, bronze, stone, silk, cloth, wax. From light passes to flat washes and ink."""
import numpy as np
from ink import *
C = lambda *c: np.array(c, float) / 255
INK = C(26, 13, 14)
def lay(col, c, k): return col + (np.broadcast_to(c, col.shape) - col) * np.clip(k, 0, 1)[..., None]
def near(paint, c, r=0.12): return step(np.abs(paint - C(*c)).sum(-1), r, r * 0.3)
def paint_hall(name, seed=1, extra=(), metal=(), line=1.0, tall=None, thin=1.0, soft=1.0, piece=0.55, slope=0.55, near_=0.02, glow=1.0, hand=0.5, foot=None, rim=0, calm=(), folder='out'):
    """extra: the model's own lights. metal: pigments that answer with a clean stroke of light. thin: how strong the lines inside a form are. soft: how soft the edges of the washes are. calm: pigments whose relief stays quiet."""
    d = load(folder, name, ['sun', 'sky', 'lamp'] + list(extra)); A = d['A']; h, w = A.shape; k = (tall or h) / 900; N_ = lambda s, i, o=3: noise(h, w, s * k + 2, seed * 31 + i, o)
    paint = np.clip(srgb(d['paint']), 0, 1); base = np.maximum(lum(d['paint']), 0.012); key, sky, lamp = (lum(d[n]) / base for n in ('sun', 'sky', 'lamp')); sky = np.clip(sky, 0, 1.2); n1, n2 = N_(120, 1, 4), N_(9, 2, 2)
    wash = (1 + 0.085 * n1 + 0.03 * n2)[..., None]; r = 0.045 * soft; w_ = lambda x, at: step(x + 0.030 * n1 + 0.010 * n2, at - r, at + r)
    ambient = 0.34 + 0.20 * w_(sky, 0.14) + 0.22 * w_(sky, 0.36) + 0.24 * w_(sky, 0.62); warm = 0.45 * w_(lamp, 0.16) + 0.55 * w_(lamp, 0.55); lit = 0.45 * w_(key, 0.14) + 0.55 * w_(key, 0.55)
    gold = sum((near(paint, c) for c in metal), np.zeros((h, w))); quiet = sum((near(paint, c) for c in calm), np.zeros((h, w)))
    col = np.clip(paint * np.array([1.03, 1.0, 0.98]), 0, 1); own = sum((np.clip(srgb(np.clip(d[e] * glow, 0, None)), 0, 1.25) for e in extra), np.zeros((h, w, 3)))
    dim = col * (C(92, 74, 84) * (0.36 + 0.86 * ambient[..., None]) + C(255, 168, 96) * warm[..., None] * 0.62) * wash; dim = dim + own * (1 - 0.35 * np.clip(dim, 0, 1))
    day = col * (C(138, 112, 104) * (0.40 + 0.86 * ambient[..., None]) + C(255, 176, 108) * warm[..., None] * 0.30 + C(255, 230, 186) * lit[..., None] * 0.80) * wash + own * 0.70
    if len(metal):
        def spot(v, a, b): v = np.array(v, float); v /= np.linalg.norm(v); return step(np.clip(d['N'] @ v, 0, 1), a, b) * gold
        hi, side = spot((-0.50, -0.55, 0.66), 0.935, 0.965), spot((0.62, -0.72, 0.18), 0.93, 0.965); day = lay(day, C(255, 246, 214), 0.80 * hi); day = lay(day, C(255, 190, 110), 0.35 * side); dim = lay(dim, C(255, 190, 104), 0.80 * side); dim = lay(dim, C(150, 122, 116), 0.30 * hi)
    inner, outer = lines(d, piece=piece, slope=slope, near=near_); crowd = blur(inner, 4 * k); inner = inner * np.clip(1.12 - 1.3 * crowd, 0.15, 1) * (1 - 0.7 * np.clip(quiet, 0, 1)) * thin
    dry = np.clip(0.80 + 0.45 * n2, 0.25, 1.1)
    def finish(c, a): c = lay(c, INK, 0.52 * a * inner * dry * line); return lay(c, INK, 0.85 * a * outer * line)
    quiet_ = lambda c, k: c + (lum(c)[..., None] * C(255, 238, 214) - c) * k   # old pigments: a little of the color has gone
    dim, day = finish(quiet_(dim, 0.08), 0.92), finish(quiet_(day, 0.20), 1.0); al = A.copy(); y = 1 - (np.arange(h)[:, None] + 0.5) / h
    if foot: al = al * step(y + 0.05 * N_(150, 8), *foot)
    if rim: al = al * step(np.minimum(np.arange(w) + 0.5, w - np.arange(w) - 0.5)[None] / w, 0, rim)
    warp = lambda x: tremble(x, hand * k, 46 * k, seed + 9); return dict(dim=np.clip(warp(dim), 0, 1), day=np.clip(warp(day), 0, 1), a=np.clip(warp(al), 0, 1))
BRONZE, GOLD, IRON = (108, 92, 62), (208, 162, 88), (70, 58, 50)
HOW = {   # how each thing is painted
    'column': dict(seed=2, metal=(GOLD,), foot=None), 'beam': dict(seed=3, metal=(GOLD,), near_=0.03), 'burner': dict(seed=4, metal=(BRONZE, GOLD), near_=0.03), 'lantern': dict(seed=5, extra=('glow',), metal=(GOLD,), glow=0.9),
    'candles': dict(seed=6, extra=('flame',), metal=(IRON, GOLD), glow=1.0, near_=0.02), 'student': dict(seed=7, thin=0.75, soft=1.5, slope=0.40, near_=0.03, hand=0.9), 'back': dict(seed=8, extra=('candle', 'door'), metal=(GOLD,), near_=0.10, line=0.8), 'ember': dict(seed=9, extra=('fire',), soft=2.0, near_=0.004, slope=0.35),
}
if __name__ == '__main__':   # a look at one: paint_hall.py NAME FOLDER
    import sys; o = paint_hall(sys.argv[1], folder=sys.argv[2], **HOW[sys.argv[1]]); h, w = o['a'].shape; bg = lambda c: np.broadcast_to(C(*c), (h, w, 3)); pic = np.concatenate([on(bg((34, 22, 22)), o['dim'], o['a']), on(bg((78, 54, 44)), o['day'], o['a'])], 1 if h > w * 0.5 else 0); save(sys.argv[2] + '/look-' + sys.argv[1] + '.png', pic, np.ones(pic.shape[:2]))
