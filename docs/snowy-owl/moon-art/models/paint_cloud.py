import sys, numpy as np
from ink import *
C = lambda *c: np.array(c, float) / 255
def lay(col, c, k): return col + (np.broadcast_to(c, col.shape) - col) * np.clip(k, 0, 1)[..., None]
def paint_cloud(name, seed=1, foot=(0.0, 0.24), k=None, folder='out'):
    d = load(folder, name, ['back', 'side', 'sky']); A = d['A']; h, w = A.shape; k = k or h / 900; back, side = lum(d['back']), lum(d['side']); curl, big = d['crack'][..., 0] * (A > 0.5), d['crack'][..., 1]; N = d['N']
    N_ = lambda s, i, o=3: noise(h, w, s * k + 2, seed * 17 + i, o); n_big, n_mid, n_fine, n_grain = N_(150, 1, 4), N_(42, 2), N_(13, 3, 2), N_(4, 4, 2)
    y = 1 - (np.arange(h)[:, None] + 0.5) / h; low = step(y + 0.07 * n_big, 0.02, 0.60)
    # each wash has an edge that is crisp in one place and lost in the next, as wet paint leaves it
    lost = 0.030 + 0.26 * step(N_(120, 5, 2), -0.10, 0.60); ragged = 0.060 * n_mid + 0.012 * n_fine
    smooth = lambda x: blur(x, 2.2 * k); wash = lambda x, at, soft=1.0: step(smooth(x + ragged), at - lost * soft, at + lost * soft)
    L = np.array([0.72, -0.36, 0.60]); own = np.clip((N @ (L / np.linalg.norm(L)) + 0.10) / 0.95, 0, 1)   # what each head would get if no other stood in its light
    s = (0.66 * np.clip((side - 0.06) / 0.66, 0, 1) + 0.34 * own) * (0.62 + 0.38 * low); up = np.clip(N[..., 2], -1, 1); grain = 1 + 0.045 * n_big + 0.022 * n_fine + 0.014 * n_grain
    inner = step(grad(blur(N, 0.7 * k + 0.3)), 0.18, 0.50) * (A > 0.5); inner = inner * np.clip(1.15 - 1.5 * blur(inner, 5 * k), 0.12, 1); rim = step(grad(A), 0.15, 0.45); _, outer = lines(d, piece=0, slope=0, near=0.030); jumps = np.clip(outer - rim, 0, 1)
    press = np.clip(0.62 + 0.75 * N_(60, 6, 2), 0.12, 1.1)   # the brush presses and lifts along its way
    turn = step(curl, 0.30, 0.90) * press; o = {}
    # moonlit: four washes from blue-gray to bare silk
    c = np.broadcast_to(C(92, 124, 146), (h, w, 3)).copy(); c = lay(c, C(70, 101, 126), 1 - wash(s, 0.20)); c = lay(c, C(136, 165, 178), wash(s, 0.40)); c = lay(c, C(190, 207, 205), wash(s, 0.60, 0.8)); c = lay(c, C(243, 238, 217), wash(s, 0.80, 0.55)); c = lay(c, C(112, 142, 156), 0.35 * (1 - low)); o['free'] = c * grain[..., None]
    # its edges only: the light comes from behind and bleeds through where the cloud is thin
    b = (np.clip((back - 0.10) / 1.05, 0, 1) + 0.10 * np.clip(up, 0, 1)) * (0.70 + 0.30 * low); c = np.broadcast_to(C(27, 40, 62), (h, w, 3)).copy(); c = lay(c, C(41, 58, 82), wash(b, 0.16)); c = lay(c, C(70, 84, 102), wash(b, 0.34)); c = lay(c, C(134, 127, 118), wash(b, 0.54, 0.8)); c = lay(c, C(222, 188, 134), wash(b, 0.72, 0.6)); c = lay(c, C(255, 238, 200), wash(b, 0.88, 0.5)); o['edge'] = c * grain[..., None]
    lit = step(blur(b, 6 * k), 0.03, 0.34)   # where no moonlight reaches, this picture is clear and the night picture below shows
    q = 0.30 + 0.46 * np.clip(up, 0, 1) * low + 0.10 * n_big; c = np.broadcast_to(C(18, 27, 44), (h, w, 3)).copy(); c = lay(c, C(27, 39, 59), wash(q, 0.36)); c = lay(c, C(38, 52, 74), wash(q, 0.54)); c = lay(c, C(52, 68, 90), wash(q, 0.70)); o['night'] = c * grain[..., None]
    for n, a, ink in (('free', 1.0, C(34, 54, 74)), ('edge', 0.8, C(17, 24, 38)), ('night', 0.8, C(8, 13, 24))):
        for m, s_ in ((inner * press, 0.30), (turn, 0.12), (jumps * press, 0.38), (rim * press, 0.62)): o[n] = lay(o[n], ink, a * s_ * m)
    side_fade = lambda e: step(np.minimum(np.arange(w) + 0.5, w - np.arange(w) - 0.5) / w, 0.0, e)[None]; fog = step(y + 0.10 * N_(170, 8), *foot) * step(y, 0.0, 0.05) * side_fade(0.03); al = A * fog; warp = lambda x: tremble(x, 1.2 * k, 50 * k, seed + 9); al = warp(al)
    return dict({n: warp(o[n]) for n in o}, a=al, edge_a=al * warp(lit))
